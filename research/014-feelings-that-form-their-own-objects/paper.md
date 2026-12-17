---
title: "Feelings that form their own objects"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Simulation only, not peer reviewed. Learning what to be alert about beat being told, when new kinds of trouble appear. Feelings shaped as fading levels lost to simple counters again."
builds_on: "research/007 (T-15, a feeling needs an object); dieabdulhadi.online/research/feelings-half-life; q/27; q/31"
code: [forming.py, fading.py, joint_check.py]
results: [results.txt, results_fading.txt, results_joint.txt]
---

# Feelings that form their own objects

## In short

Research 007 found that a feeling needs an object: one alert for each thing it is about, not one global mood. But in 007 the designer was told in advance what the kinds of trouble were. A being that grows will meet kinds of trouble nobody designed for.

So I let the worker learn the objects itself. Every task happens in one of 30 contexts. Trouble comes from hidden sources, each touching a few contexts, and new sources keep appearing. The worker links two contexts whenever it finds mistakes in both close together, and when it finds a mistake it raises its alert in that context and in the contexts linked to it.

**Learning the objects won.** When new kinds of trouble kept appearing, the learning worker cost about 16% less than the best worker whose objects were fixed by its designer (13,623 against 16,155). When no new kinds appeared, it cost only 2% more than the designed one (9,899 against 9,710), so learning costs little when the designer was right.

**The feeling shape did not win.** In both worlds, a plain counter ("check the next n tasks here") beat a fading level with a half-life, by 919 and 556. *Correction (014c, below): with fairer tuning the gap in world A shrank to 71, a tie, and the best fading level behaved like an on-off switch.* This is the third test in this project in which fading levels did not beat counters. What matters is what the alert is about and that the being can learn it, not the shape of the fading.

## 1. What is already known

- **Feelings have objects.** Philosophers call this intentionality: fear is fear *of* something (Brentano, 1874). Appraisal theories of emotion say an emotion starts with judging something as good or bad for me (Lazarus, 1991; Scherer, 2001).
- **Animals learn what to fear from experience.** Fear conditioning links a neutral cue to harm after a few pairings (Pavlov; LeDoux, *The Emotional Brain*, 1996). Taste aversion can form in one pairing (Garcia and Koelling, 1966).
- **Things that happen together get linked.** "Cells that fire together wire together" (Hebb, 1949). In statistics, learning which variables move together is clustering or structure learning.
- **This project.** 007 (T-15): feelings by kind tie with timers by kind, and a single global worry is no better than never checking. The feelings paper (dieabdulhadi.online/research/feelings-half-life) asked for a world with many kinds of trouble.

## 2. The test

**World.** One task a minute for 20,000 minutes. Each task happens in one of 30 contexts (a place, a person, a kind of job), at random. Trouble comes from hidden sources. Each source touches 3 random contexts and has bad stretches lasting about 500 minutes; inside one, half of the tasks in its contexts go wrong. Outside, 1% go wrong. The world starts with 3 sources; in world A about 8 more are born at random during the run, each touching new random contexts; world B keeps only the first 3. A check costs 1 and catches the mistake; a missed mistake costs 20. The worker learns a task was wrong only by checking it.

**Workers.**

| Worker | What its alerts are about |
|---|---|
| one worry | one fading level for everything |
| designed timers / designed worries | the designer knew the 3 starting sources: one alert per source plus one for "everything else" |
| timers by context / worries by context | one alert per context, no links |
| forming timers / forming worries | one alert per context, plus learned links: a mistake found in one context raises the alert in the contexts it has been linked with |

A **timer** checks the next n tasks in its context after a found mistake. A **worry** is a level that fades with a half-life and checks with chance level/(k + level). Every worker also checks a small share of tasks at random. All tuned workers got the same search (three passes of coordinate search over their own grid) on training seeds 0 to 9, and were scored on held-out seeds 10 to 39.

## 3. Results

Mean cost on 30 held-out runs (lower is better). The difference is paired against forming worries, with its standard error.

| Worker | World A: new kinds appear | World B: only the known kinds |
|---|---|---|
| never check | 29,853 | 15,761 |
| always check | 20,000 | 20,000 |
| one worry | 18,546 | 14,038 |
| designed worries | 18,243 | 11,912 |
| designed timers | 16,155 | **9,710** |
| timers by context | 15,075 | 11,486 |
| worries by context | 14,487 | 10,910 |
| forming worries | 14,542 | 10,455 |
| forming timers | **13,623** | 9,899 |

Forming timers against forming worries: −919 (se 121) in world A, −556 (se 138) in world B. *These gaps come from one-setting-at-a-time tuning; see the correction (014c).*

## 4. What this means

1. **Learned objects beat given ones when the world changes.** With new kinds of trouble arriving, every worker with one alert per context, with or without learned links, beat every worker whose alerts were tied to the designer's kinds. The best learner cost 2,532 less than the best designed worker.
2. **Linking helps counters a lot and fading levels little.** Learned links cut the counter's cost from 15,075 to 13,623 in world A and from 11,486 to 9,899 in world B. For fading levels they made no clear difference in world A (14,487 against 14,542) and a small one in world B. A link tells the counter where to start checking at once; a fading level already spreads its checks over time, so it gains less.
3. **When the designer was right, learning costs little.** In world B the designed timers won, but the learner was within 2% of them.
4. **Fading levels did not beat counters again** (and, after the correction in 014c, tied them). The original feelings paper, 007 and now this test all point the same way: in these worlds, the half-life shape of a feeling adds nothing over a counter. I keep reporting it because the claim that feelings are the better design was my hypothesis, and it has not survived.

## 5. New theory: objects are learned, not given (T-25)

**My theory:** a digital being's alerts should attach to objects it discovers itself, by linking the places where it finds trouble close together in time, not only to categories its designer fixed in advance. This is how her feelings can grow with her. It fits Hadiya's canon (feelings as numbers, a being that grows) and the animal evidence (fear is learned from experience).

What survives from the feelings hypothesis is not the fading shape but two things: an alert has an object (T-15), and the objects are learned (T-25).

**What would prove it wrong:** a world with new kinds of trouble in which workers with designer-fixed objects match or beat workers that learn their objects; or a learner whose links spread alarm so widely that it checks nearly everything (in my runs it did not: forming timers stayed well below "always check").

## 6. Limits

- The world is built. Thirty contexts, three contexts per source, 500-minute stretches and the costs are chosen, not measured.
- Sources here never die, so old links never go stale. A real being would need links that fade when trouble stops arriving together.
- One forming-worries setting ended at the edge of its grid in world A (link strength a = 0.06, the smallest tried), which means links were close to useless there; the worker without links is already in the table.
- "Designed" workers were given the first three sources exactly. A real designer would guess less well, which would make learning look better than it does here.

## 7. Next tests

1. ~~Links that fade when two contexts stop failing together (sources that die).~~ Done in the addendum (014b): no clear gain at these timescales.
2. Learned objects plus the immune system of 009: alerts about senders and wordings formed from found attacks.
3. A being that names the objects it formed, so her creator can see what she has learned to be careful about.

## Correction (014c): fairer tuning

After research 025 showed that my one-setting-at-a-time tuning can get stuck, I searched each worker's main settings jointly in world A (`joint_check.py`, `results_joint.txt`). Where a setting ended at the edge of its range, I widened the range.

| Worker (world A) | First tuning | Joint and widened search |
|---|---|---|
| designed timers | 16,155 | 16,155 |
| designed worries | 18,243 | 17,113 |
| forming worries | 14,542 | 13,694 |
| forming timers | 13,623 | 13,623 |

1. **The main result stands.** Learned objects still beat designed ones by a wide margin: 13,623 against 16,155.
2. **The fading-level result changes.** The gap between counters and fading levels with learned objects shrank from 919 to 71, a tie. The best fading level used a very small k (0.004), which makes it check almost certainly while any level remains, an on-off switch with a time limit. Left to tune itself, a feeling became a counter.
3. **World B was not rechecked.** Its gap of 556 may shrink the same way.

So the honest summary is: the shape of a feeling neither helps nor hurts once it is tuned fairly. What it is about, and whether she learns that, decides the outcome.

## 8. Addendum (014b): links that fade

In 014, sources of trouble never died, so a learned link never went stale. `fading.py` lets sources die as well. In world C a source lives about 5,000 minutes; in world D, about 1,000. A new worker's links halve every L minutes, with L tuned like every other setting. Only timers were tested, since they beat fading levels in 014.

| Worker | World C (sources die) | World D (short-lived sources) | World A (never die) |
|---|---|---|---|
| designed timers | 10,333 | 5,712 | 16,155 |
| timers by context | 9,839 | 5,712 | 15,075 |
| forming timers, links kept | 9,553 | 5,712 | 13,623 |
| forming timers, links fade | **9,521** | 5,712 | **13,475** |

1. **Learned objects still beat designed ones when sources die**: 9,521 against 10,333 in world C (paired difference 812, standard error 297).
2. **Fading links made no clear difference.** They were ahead by 32 (se 141) in world C and 148 (se 121) in world A, both within noise. At these timescales, stale links are rare enough that keeping them costs little. The tuned half-lives were long (4,000 and 8,000 minutes).
3. **In world D, checking never paid.** Every worker settled on never checking (5,712), because trouble came and went too fast to catch. This marks a boundary: alerts only help when trouble lasts long enough to be found and acted on.
4. **The world A column reproduces 014's numbers exactly** (16,155 and 13,623), which checks the new code against the old.

T-25 holds when sources die. Making the learned links fade is not needed at these timescales. I keep it as an option for worlds where trouble moves faster but still lasts long enough to catch.

## 9. Run it yourself

Python 3, standard library only. It takes about a minute and a half.

```
python forming.py
python fading.py     # the addendum (014b), about a minute
python joint_check.py   # the correction (014c), about 5 minutes
```
