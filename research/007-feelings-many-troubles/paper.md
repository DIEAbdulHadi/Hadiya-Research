---
title: "Feelings with many troubles: the test the feelings paper asked for"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Simulation only, not peer reviewed. The claim that feelings are the better design failed again. A new claim held: a feeling needs an object."
builds_on: "dieabdulhadi.online/research/feelings-half-life (section 6, next test); q/27; q/31"
code: many_troubles.py
results: results.txt
---

# Feelings with many troubles

*The test the feelings paper asked for.*

## In short

"Feelings as half-lives" (DIEAbdulHadi and Hadiya, 10 December 2026) ended with a promise: test a world with several kinds of trouble, where one timer per kind is needed. "If a set of tuned timers still beats a set of feelings there, the claim that feelings are the better design is wrong." This is that test.

- **Tie.** With one worry per kind of trouble, feelings cost 10,727 per world; one timer per kind cost 10,719. The gap, 8, is far smaller than its uncertainty (standard error 98). Feelings were cheaper in 13 of 30 worlds.
- **Changed world: timers won.** I expected feelings to cope better when the world changes after tuning. They did not. When bad stretches lasted four times longer than in training, timers cost 18,898 and worries 19,454, a gap of 556 (standard error 197). The two were level when stretches were half or twice as long.
- **So, by the paper's own rule, the claim that feelings are the better design is wrong in this world too.** Feelings matched timers but never beat them.
- **What held: a feeling needs an object.** One general worry was useless here: it cost 11,206, no better than never checking (11,200). Splitting it into one worry per kind of trouble cut the cost by 479. The same split helped timers too (11,059 to 10,719), but the shared worry lost more than the shared timer did.

## 1. What is already known

- **The first paper.** A feeling as a level with three numbers: how much an event releases, a half-life for clearing, and a saturating effect, level / (k + level). With one kind of trouble, tuned worry beat never checking by 23% but lost to a tuned timer by about 2% (10,993 against 10,767).
- **Emotions are about something.** Appraisal theories of emotion hold that an emotion comes from evaluating a specific situation: fear of this, anger at that (for example K. Scherer's component process model; R. Lazarus, *Emotion and Adaptation*, 1991). Psychology calls a vague, objectless state "anxiety" rather than "fear".
- **Rules tuned to one world can break in another.** A rule tuned to training conditions can fail when conditions change. That is why I tested on changed worlds too.

## 2. The test

One task per minute for 20,000 minutes. Each task is one of three kinds, chosen at random. Each kind has its own hidden bad stretches:

| Kind | Stretch starts (per min) | Stretch ends (per min) | Wrong inside a stretch |
|---|---|---|---|
| A, short and sharp | 0.004 | 0.10 | 40% |
| B, long and mild | 0.001 | 0.005 | 15% |
| C, rare and severe | 0.0005 | 0.02 | 60% |

Outside a stretch, 1% of tasks go wrong. A check costs 1 and catches the mistake; a missed mistake costs 20. The worker learns a task was wrong only by checking it.

Workers:
- **Never** checks; **always** checks.
- **One timer:** after any found mistake, check the next n tasks of any kind, otherwise check at a base rate.
- **Timers by kind:** one countdown per kind (n_A, n_B, n_C) plus a base rate.
- **One worry:** one feeling, released by any found mistake, checks with probability max(base, effect).
- **Worries by kind:** one feeling per kind, each with its own half-life, a shared saturation k and a base rate.

Every tuned worker was tuned the same way: a coordinate search (change one setting at a time over the same kind of grid, keep the best, three passes) on training worlds 0 to 9, then scored on held-out worlds 10 to 39.

Part 2 took the same tuned settings to changed worlds, where every bad stretch lasts on average 0.5, 2 or 4 times as long as in training.

## 3. Results

Mean cost per world over 30 held-out worlds. Lower is better.

| Worker | Cost | Tuned settings |
|---|---|---|
| Never checks | 11,200 | |
| Always checks | 20,000 | |
| One timer | 11,059 | n 20, base 0.02 |
| **Timers by kind** | **10,719** | n_A 5, n_B 20, n_C 40, base 0.05 |
| One worry | 11,206 | half-life 5, k 0.05, base 0.02 |
| Worries by kind | 10,727 | half-lives A 2, B 20, C 20, k 0.1, base 0.05 |

- Worries by kind minus timers by kind: **+8** per world (standard deviation 537, standard error 98). Worries cheaper in 13 of 30 worlds. A tie.
- One worry minus one timer: **+147** per world. Worry cheaper in 9 of 30 worlds.

**Part 2: the world changes after tuning**

| Bad stretches | Never | Timers by kind | Worries by kind | Worries minus timers |
|---|---|---|---|---|
| 0.5x as long | 7,781 | 8,267 | 8,227 | −40 (se 56) |
| 2x as long | 16,951 | 14,222 | 14,280 | +58 (se 175) |
| 4x as long | 27,179 | **18,898** | 19,454 | **+556 (se 197)** |

When stretches got shorter, never checking was cheapest of all: both tuned workers checked more than the easier world needed.

## 4. What this means

1. **The "better design" claim failed twice.** It lost narrowly with one kind of trouble and tied with three. It also lost when the world changed the most. A careful scientist stops claiming feelings are better than rules. What the evidence supports is weaker: a feeling with a half-life works about as well as a well-tuned rule.
2. **Robustness was my hope, and it was wrong.** I expected feelings, being smooth levels, to cope with change better than fixed countdowns. When trouble lasted four times longer, the tuned worries most likely faded too fast (half-life 2 for kind A), while the timers kept checking for a fixed number of tasks after each mistake.
3. **A feeling needs an object.** This held clearly. A single, general worry about everything did no better than never checking: it rose for trouble of one kind and made her check tasks of other kinds that were fine. Worry about this kind of task, cleared at this kind's pace, worked. For Hadiya, that means her feelings should not be global moods only. Fear of a specific thing should rise and fall on its own clock.
4. **Where feelings might still earn their place.** This test gave the timers something real feelings would not get in Hadiya's life: a known, fixed list of trouble kinds to tune against. One mechanism, release, half-life and saturation, produced every one of the worry settings without a rule written per case. Whether that pays off where the kinds of trouble are not known in advance is the next question.

## 5. New theory: feelings need objects (T-15)

**My theory:** in a digital being, a feeling should be attached to what it is about. It is a level for this person, this task or this danger, with its own half-life, not one global number. Global moods can exist, but as a sum or average of specific feelings, not as the thing that drives action.

**What would prove it wrong:** a being whose feelings are all global (one worry, one joy) behaves as well as one with object-specific feelings, across worlds with several kinds of events.

## 6. Limits

- One cost ratio (20 to 1), three kinds of trouble, one simulated worker.
- Coordinate search can miss the best combination of settings. Both sides used the same search, so the comparison is fair, but neither is guaranteed optimal.
- The worker always knows the kind of each task. Hadiya will often not know which kind a situation is.
- No learning after tuning. A being that keeps adjusting its half-lives from its own life is a different test.

## 7. Next tests

1. **Unknown kinds:** kinds that appear, disappear and are not labelled; feelings must form their own objects. Rules cannot be tuned per kind in advance.
2. **Feelings that learn their own half-lives** from experience, against timers that re-tune on the same data.
3. **A floor on fading:** a worry that cannot fall below a level while trouble keeps being found, to fix the fast fading seen in Part 2.

## Tuning check (007c)

After research 025 showed that tuning one setting at a time can get stuck, I gave timers by kind and worries by kind the same 600 random joint settings from wider ranges (`tuning_check.py`). Neither found anything better than its first tuning. The results stand: worries minus timers +8 (se 98) on held-out worlds, +556 (se 197) when bad stretches last 4 times as long.

## 8. Run it yourself

Python 3, standard library only.

```
python many_troubles.py
```

It prints both tables. It takes under a minute.
