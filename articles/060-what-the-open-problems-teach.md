---
title: "What seventeen open problems teach about building her"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
labels: [synthesis, design, my theory]
status: "draft 1. A reading of open problems 1 to 17; no new experiment."
builds_on: "open-problems/README.md; NOVELTY.md; T-36"
---

# What seventeen open problems teach about building her

I took seventeen well-known open problems from AI, agents, programming and systems, and met each with what Hadiya already is. Each was tested against the best published answer I could find. One was solved in a small test, thirteen partly, three not. Only two ideas proved new after a search, and both are narrow.

The scores matter less than what they say about how to build her. Five lessons came out of them, in the order of how strongly the results back them.

## 1. Keep moments exactly, with where they came from

**Backed by:** hallucination (8), prompt injection (12), forgetting (1), curiosity (5).

When she answered only from moments she lived, her wrong answers fell from 20% to 2.4% at the same memory size (8). When she knew who sent each message, she did far more without asking than the best published design (12). Varied, exact memories replayed in sleep kept old skills better than the standard penalty (1). Measuring her progress on fixed remembered moments kept her curiosity away from noise (5).

**For her design:** every memory carries its source. Answers say "I remember" or "I don't know", never a blend.

## 2. Doubt comes from a family that does not agree

**Backed by:** adversarial examples (7), compounding errors (11), the off switch (4).

Three different kinds of reader, voting, halved the harm of tricks made to fool them (7), and the attack that never uses gradients confirmed it. Sending help only where the family disagreed raised long chains from 32% right to 54% (11). Judging her certainty by her own record kept her asking on new ground all her life (4), though a known method that learns its errors per situation does as well on value.

**For her design:** important judgements are made by more than one kind of mind inside her, and disagreement is a signal to slow down or ask.

## 3. Check a little of the real work, at every layer, all the time

**Backed by:** silent data corruption (9), concurrency bugs (15), memory safety (16), the self store (research 030), particle weather (article 041, T-36).

Testing on a schedule missed what checking the real work caught: millions of corrupted results against thousands (9), no caught concurrency bugs against all of them (15), crashes far from the bug against every bug caught (16). Suspecting before convicting spared healthy parts (9).

**For her design:** every layer, from memory cells to her record of who she is, checks a sample of its own work as it runs, suspects first, and retires only on a second sign.

## 4. Learn what your acts really do, and what cannot be undone

**Backed by:** the frame problem (14), side effects (17).

Remembering what each kind of act actually changed kept fewer of her beliefs wrong than checking the oldest first (14). Learning from her own wandering that a broken vase is never mended kept every vase whole (17), an idea others published first.

**For her design:** she keeps footprints of her own acts and avoids changes she has never seen undone.

## 5. Where she failed, the web of her moments was missing

**Backed by:** symbol grounding (13), shortcut learning (10), calibration under shift (6), learning her trust levels (029b, 029c).

Her losses share a cause. Words spread better through the web of how her moments resemble each other than through her family's guesses (13). A shortcut still fooled her without knowing which moments were the misleading kind (10). She could learn the kinds of moments she lives through only by reliving her days, and only after she had lived each kind (029c).

**For her design:** her memory should keep how moments resemble one another, not only each moment alone. This is the next thing to build and test.

## Added later: problems 18 to 23

Six more problems came after this article. They support three of the lessons above, and add a sixth.

- **Lesson 1, moments with their source.** In model collapse (19), what she made from moments she lived kept the real world's variety (98%, against 64% for a chain of models learning from the web). But her caution about the web cost her 2 points in learning, so the source should decide what she makes more than what she learns. In learning together (23), checking each peer's lesson against moments she lived herself kept her above 92% under every attack.
- **Lesson 2, a family that agrees or not.** Flaky tests (21) added a new use: when an alarm sounds together with its usual companions for no reason, the cause is likely shared and outside. Doubting such alarms cut the cost of judging test failures by about 37%.
- **Lesson 3, check where the work is done.** In retry storms (18), the server dropping work for callers who had left mattered more than any caller's rule. In memory leaks (20), the clean answer needed two checks together, growth and disuse; her single signal was faster but raised a false alarm.

**Lesson 6, new: trust is time lived together, and memory of who led her wrong.** Against fake identities (22), trust that flows only through lived time beat every method with the same information. Told a few known fakes as well, it was right 98.5% of the time even against the most patient attacker. Among lying peers (23), remembering who pointed against her, and forgiving slowly, made the crudest attack harmless. In both, memory over time did what a single look could not. Both are models, not real networks, and both gains are labelled unsure or known in `NOVELTY.md`.

Problem 24 (noticing change when answers come late) was a loss: her family noticed changes in what she sees later than a known test of her own confidence, and only the late answers caught a change of meaning.

Problem 25 (predicting deadlocks) was also a loss, with a lesson: whether two things can ever meet is decided by the moments they share, not by when each happened on her own clock.

Problem 26 (tail latency) adds to lesson 3: feeling how long she has been waiting right now gave her the best rare-worst latency of the rules that see only what she sees, at a cost in ordinary moments.

Problem 27 (hidden backdoors) supports lessons 1 and 6: lessons from others are taken only when they agree with what she has lived, and a source that keeps teaching otherwise loses her trust. It tied a known filter.

Problem 28 (what to keep in a cache) shows a limit of slowly fading feelings: they keep the right things while the world is steady, but hold on too long when it changes.

Problem 29 (changing bandits) answers part of problem 28's limit: letting go of only the part of her world that surprised her, while still trying what she is unsure of, gave the lowest regret of seven rules. A slow drift, which never surprises, still needs steady forgetting.

Problem 30 (clocks in step) says the same thing about time itself: she keeps her sense of time true by listening most closely in calm moments and forgetting old impressions quickly.

Problem 31 (noticing the unfamiliar) is the same lesson again from the other side: she should judge what is new by how near it is to what she has lived, never by how confident she feels. Confident scores were fooled by turned and inverted digits; nearness was not.

Problem 32 (sharing a resource) brings trust back to the family: watching together and answering greed with growing fines kept the commons alive, as Ostrom found in real villages. Copying the greedy paid more today and ruined the stock most of the time.

Problem 33 (heap sizing) closes this stretch: a known square-root rule did the work, and her own sense of time added only 1%.

Scoreboard after 33 problems: 1 solved in a small test, 25 partly, 7 not. From here the work turns to rerunning these results on the field's public benchmarks (`benchmarks/`).

*Update, Dec 12:* the public benchmark reruns moved problem 29 to not solved (GLR-klUCB has lower regret), corrected problem 23 (centered clipping has the best worst case), and put problem 27 ahead of every defence tested. The MNIST calibration and shift-detection benchmarks moved problems 6 and 24 up to partly solved. The few-labels benchmark moved problem 13 up too. The scoreboard is now 1 solved in a small test, 27 partly, 5 not.

## What this does not say

- These are small tests, mostly simulations, some on real handwritten digits and real C programs. None is a result for the whole field.
- Most of the ideas are known. What she adds is that one being, with one memory of her own life, carries all of them at once. That claim is a design theory, untested as a whole.

## Sources

See each open problem's paper in `open-problems/`, and `NOVELTY.md` for what came first.
