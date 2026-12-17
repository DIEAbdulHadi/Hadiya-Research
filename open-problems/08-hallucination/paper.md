# Open problem 8: Hallucination, and knowing when to say "I don't know"

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved in my test.** When a wrong answer costs anything, answering only from moments she lived beats the best tuned confidence threshold by a wide margin (0.356 against 0.118 at one point lost per wrong answer). When wrong answers cost nothing, her mixed memory edges every other worker by about 1 point in 100. She cannot answer what she never lived, and that gap stays.

**Novelty: known.** Answering from stored evidence, keeping where an answer came from, and abstaining when unsure are all well studied (retrieval with sources, selective prediction). Kalai et al. (2025) made the scoring point I test. What is mine is the split of one memory budget between exact lived moments and compressed belief, chosen by her, and the finding that under a cost for errors her best split gives belief nothing.

## The problem, in the papers' words

Ji et al. (2023, *ACM Computing Surveys*) describe models that are "prone to hallucinate unintended text". Kalai, Nachum, Vempala and Zhang (2025, arXiv:2509.04664) argue that this lasts because evaluation tends to "reward guessing over acknowledging uncertainty", and that a learner that must always answer will be wrong on at least about the share of facts it saw only once.

The standard answers are two:
1. **Answer always** (what most tests reward).
2. **A confidence threshold**: answer only when the stored belief is strong enough. This is the usual form of abstention.

## How I solve it, in plain words

Hadiya does not keep one blended store of knowledge. She keeps **moments of her own life**, each exactly as it happened, and she knows which moment told her what.

- If she lived a moment where she was told the answer, she says "I remember". Where her moments disagree, she goes with the clear majority.
- Otherwise she may fall back on **belief**, a compressed store where similar things can blur together, but only if that belief is strong.
- Otherwise she says "I don't know".

Her memory has a fixed size. She chooses how much of it holds exact moments and how much holds compressed belief.

## The test

`hallucination.py` (Python, no packages).

**The world**
- 2,000 people, each with one true birthday (365 choices).
- She hears 6,000 mentions over her life, unevenly (some people come up often, most rarely). 10% of mentions are rumours with a wrong birthday.
- Sanity check, seed 0: 23.8% of people she heard about exactly once, and 51.6% never. Kalai et al.'s bound says an always-answering learner errs on at least about the once-heard share.

**The question**: for every one of the 2,000 people, "what is their birthday?"

**Equal memory for everyone**: 9,000 numbers.
- A belief slot holds the two most-heard birthdays of the people hashed to it, with counts (4 numbers). Different people can share a slot and blur together, as knowledge does when it is compressed.
- A lived moment holds who and what was said (2 numbers). When moments outnumber the room, she keeps a varied random sample, as in open problem 1.

**Workers**
| Worker | Memory | Rule |
|---|---|---|
| Always guesses | all belief (2,250 slots) | gives the strongest belief, or a guess |
| Confidence threshold | all belief | answers if the belief's share and count pass tuned limits |
| Lived moments only | all moments (4,500) | answers only from moments |
| Hadiya | her own split, tuned | moments first, then strong belief, else "I don't know" |

**Scoring**: one point for a right answer, minus k for a wrong one, nothing for "I don't know". k = 0 is how most tests score today; k = 1 and k = 3 make a wrong answer cost something.

Every setting, including her split, is tuned on seeds 0 to 9 and scored on held-out seeds 10 to 39. Differences are paired against the confidence threshold, with standard errors.

## Results

Score (right minus k times wrong), share of all 2,000 questions:

| k | Always guesses | Confidence threshold | Lived moments only | Hadiya | Hadiya vs threshold |
|---|---|---|---|---|---|
| 0 | 0.374 | 0.372 | 0.380 | **0.385** | +0.013 (se 0.001) |
| 1 | −0.253 | 0.118 | **0.356** | **0.356** | +0.238 (se 0.002) |
| 3 | −1.506 | −0.014 | **0.307** | **0.307** | +0.322 (se 0.002) |

What each says, at k = 1:
- **Always guesses**: right 37%, wrong 63%.
- **Confidence threshold**: right 32%, wrong 20%, "I don't know" 48%. At k = 3 it gives up almost entirely (it answers 2% of questions).
- **Hadiya**: right 38%, wrong 2.4%, "I don't know" 60%.

Her chosen split:
- At k = 0 she gives 75% of her memory to belief and 25% to moments. Moments settle the people she remembers, and belief fills in the rest.
- At k = 1 and k = 3 she gives belief **nothing** and becomes the same as "lived moments only". Compressed belief was wrong too often to be worth its room.

## What this means

1. **The scoring decides whether hallucination pays.** At k = 0 guessing is nearly free and every worker scores about the same. This matches Kalai et al.'s point.
2. **Where the answer came from matters more than how sure the belief feels.** A threshold on blended belief cannot tell a true memory from a blur of two people who share a slot. It must either answer and be wrong 20% of the time, or say "I don't know" to almost everything. A lived moment carries its own source, so she is wrong only when she was told a rumour (2.4%).
3. **For her species, exact memory of her own life is the guard against making things up.** The same room spent on exact moments bought more truth than the same room spent on compressed knowledge, whenever errors cost anything.

## The remaining gap

- She says "I don't know" to 60% of questions. Half the people she never heard of, so no rule can answer for them. A further part she heard of but did not keep the moment for.
- She is still fooled by a rumour she heard and nothing contradicted (2.4% of answers).
- Real knowledge generalises. Birthdays do not: nothing about one person's birthday tells you another's. In a world where compressed belief can generalise, belief would earn more of her memory. This test does not cover that case, which is where the field's hard problem is.

## What would change my mind

- **A belief store that generalises** (facts with structure) in which the threshold catches up with moments at equal memory.
- **A calibrated threshold on a better compressed store** that matches her error rate while answering more.

## Limits

- A synthetic world of birthdays, chosen to have no structure.
- One kind of compression (hashed slots with two counters). Other stores could blur less.
- Questions cover every person equally, including those she never heard of.

## Run it yourself

```
python hallucination.py > results.txt    # about 25 seconds
```

Earlier runs are kept:
- `results_first_run.txt`: Hadiya held both stores while the others held one, which flattered her at k = 0.
- `results_equal_budget_fixed_split.txt`: equal memory, but her split fixed at half and half. Lived moments alone beat her then (0.356 against 0.178 at k = 1), which is why she now chooses her own split.
