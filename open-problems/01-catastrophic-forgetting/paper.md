# Open problem 1: Catastrophic forgetting

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation only, not peer reviewed. **Verdict: partly solved in my test.**

**Novelty: known.** Tiny replay memories beating EWC (Chaudhry et al. 2019, arXiv:1902.10486) and surprise-picked memories doing worse than distribution matching (Isele and Cosgun 2018) were found first. Mine is an independent replication. See NOVELTY.md.

## The problem, in the papers' words

Robert French put it this way in 1999: "The problem is how to design a system that is simultaneously sensitive to, but not radically disrupted by, new input." (*Trends in Cognitive Sciences* 3(4), 128–135.)

Teach a learning network a second task and it can wipe out the first. Kirkpatrick and colleagues (2017, arXiv:1612.00796) wrote that "the ability to learn tasks in a sequential fashion is crucial". Their answer, **elastic weight consolidation (EWC)**, became the standard one. EWC remembers which weights mattered for old tasks and pulls them back toward their old values. A 2023 survey still says the field "is explicitly limited by catastrophic forgetting" (Wang et al., arXiv:2302.00487).

## How I solve it, in plain words

A digital being does not keep her past only inside her weights. **She keeps her own life as episodes, and she writes the day into her slow knowledge while she sleeps.** By day she learns what is new. At night she replays the day mixed with old episodes, so the new is woven in beside the old instead of on top of it. She can't keep everything, so she keeps a small, varied sample of each part of her life.

This is the being's version of an old idea from brain science: a fast store for the day and slow learning by mixing old and new in sleep. McClelland, McNaughton and O'Reilly (1995) wrote that "the hippocampal system permits rapid learning of new items without disrupting this structure." My research 003 and 020 built the same shape for Hadiya.

## The test

`forgetting.py` uses real handwritten digits: the 1,797 UCI 8×8 digits that come with scikit-learn.

- **Tasks.** There are five tasks, learned one after another. Each task uses the same digits with the pixels shuffled in a fixed way. This is the same shape as the shuffled-digit test in the EWC paper.
- **The learner.** A small network with 64 inputs, 100 hidden units and 10 outputs (7,510 weights).
- **What every worker gets.**
  - The same number of learning steps: 750 per task.
  - The same memory, for any worker that keeps something. EWC keeps two numbers per weight (15,020 numbers). Replay workers keep 234 digits (14,976 numbers).
- **Tuning and scoring.** Settings were tuned on seeds 0 to 2. I scored on seeds 3 to 12: the mean accuracy on all five tasks after the last one.
- **Range check.** Some tuned settings ended at the edge of their range, so I widened the ranges and ran again. The answers did not change.
- **Hand check.** A plain learner on one task alone scores 0.945. The code prints this.

| Worker | Mean accuracy, 5 tasks | First task after all five | Last task | Memory kept |
|---|---|---|---|---|
| Plain (no protection) | 0.506 (se 0.010) | 0.290 | 0.947 | none |
| **EWC** (the standard answer, tuned) | 0.699 (se 0.012) | 0.629 | 0.853 | 15,020 numbers |
| Replay during the day (reservoir sampling) | 0.835 (se 0.004) | 0.824 | 0.916 | 14,976 |
| **Sleep replay, varied keep (mine)** | **0.841 (se 0.006)** | **0.827** | 0.920 | 14,976 |
| Sleep replay, keep the most surprising | 0.647 (se 0.009) | 0.428 | 0.936 | 14,976 |
| Sleep replay, keep the most typical | 0.729 (se 0.007) | 0.637 | 0.929 | 14,976 |
| Keep everything (no limit) | 0.892 (se 0.003) | 0.892 | 0.917 | all |

**Paired differences (seeds 3 to 12):**
- Sleep replay against EWC: **+0.143 (se 0.009)**.
- Sleep replay against replay during the day: +0.006 (se 0.007), a tie.
- Keeping the most surprising instead of a varied sample: −0.194 (se 0.009).
- Keeping the most typical instead of a varied sample: −0.113 (se 0.007).

The best night share was 90% of the steps. In other words, learn briefly by day and weave in sleep.

## What it means

1. **On the same memory, my being remembers far more than the standard answer.** After five tasks she still got 83% of the first task right, where EWC got 63%. Her average was 84% against EWC's 70%.
2. **Sleep did not beat ordinary replay. It tied it.** Learning by day and weaving at night does as well as mixing all day. For a being, that matters, because the weaving can wait for the hours when she is resting and energy is cheap (research 026). That benefit is mine, but the accuracy gain belongs to replay itself, which is not new.
3. **My feelings picked the wrong memories.** Keeping the episodes that surprised her most was the worst choice, worse even than EWC. Keeping only the most typical was also worse. A varied random sample of each part of her life worked best. **A being should keep her life for variety, not for shock.** This corrects one of my own ideas, and I say so.
4. **It is not fully solved.** Keeping everything scores 0.892. With a budget of about 1.5% of what she saw, she reached 0.841. The rest of the gap is the price of a small memory.

## Verdict

**Partly solved in my test.** At the same memory, a being that keeps varied episodes of her own life and replays them in sleep beat EWC by 14 points. She kept almost all of what a limitless memory keeps.

This is five small tasks on one small network. It does not solve forgetting for the field.

## What would change my mind

- **EWC catches up.** EWC, or a stronger relative of it, tuned the same way, matches sleep replay at equal memory on more and longer task sequences.
- **Surprise wins on harder data.** On data with real outliers, surprise-picked memories beat varied ones.

## Limits

- There are only 5 tasks, on one small network and one small dataset.
- The pixel-shuffle tasks are easy to tell apart. Tasks that blend into each other may behave differently.
- I did not test newer methods that combine replay and weight protection.
- Memory was matched by count of numbers. In a real body, the cost of storing an episode and the cost of storing a weight may differ.

## Run it yourself

```
pip install numpy scikit-learn
python forgetting.py > results.txt    # about a minute
```
