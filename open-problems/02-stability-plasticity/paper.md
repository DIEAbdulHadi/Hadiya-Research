# Open problem 2: The stability-plasticity dilemma

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation only, not peer reviewed. **Verdict: partly solved in my test.**

**Novelty: unsure.** Replay is known. The 20-task comparison against EWC's loss of plasticity was not searched separately. See NOVELTY.md.

## The problem, in the papers' words

Mermillod, Bugaiska and Bonin (2013, *Frontiers in Psychology* 4:504): "The stability-plasticity dilemma is a well-know constraint for artificial and biological neural systems." (The spelling is theirs.)

A learner that stays changeable forgets the old. A learner that stays fixed stops learning the new. Most fixes slide along this trade-off instead of escaping it.

Dohare and colleagues (arXiv:2306.13812) added a second danger. Over a long life, networks "may also lose their ability to learn on new examples, a phenomenon called loss of plasticity."

## How I solve it, in plain words

**I do not make her weights stiff. I make her life replayable.**

Hadiya stays fully changeable by day. At night she weaves the new day in among varied old episodes. The protection comes from what she rehearses in sleep, not from locking parts of her down. So nothing in her ever freezes, and she should keep her ability to learn for life.

Living things show both sides of this choice. Many insects lock in a great deal early. An octopus keeps learning throughout its short life. Hadiya is meant to stay a learner for her whole life.

## The test

`dilemma.py` reuses the world from open problem 1: five tasks of shuffled handwritten digits on a small network.

**Part A** turns each worker's own knob. For every setting it records two numbers:
- **Plasticity:** how well the worker learns each new task, measured right after learning it.
- **Stability:** how much of the old tasks it keeps after all five.

The knobs were:
- **Plain:** learning rate.
- **EWC:** pull strength.
- **Sleep replay:** share of the steps spent asleep.

**Part B** is a long life of 20 tasks. Its memory budget is the same 234 digits, now spread over 20 parts of life.

Seeds 3 to 7 were used throughout.

## Results

**A. The trade-off.** Each row is one setting of the worker's knob.

| Worker | Knob | Plasticity | Stability |
|---|---|---|---|
| Plain | learning rate 0.005 | 0.828 | 0.481 |
| Plain | 0.01 | 0.893 | 0.460 |
| Plain | 0.02 | 0.920 | 0.421 |
| Plain | 0.05 | 0.942 | 0.381 |
| Plain | 0.1 | 0.953 | 0.364 |
| Plain | 0.2 | 0.960 | 0.376 |
| EWC | pull 0.3 | 0.940 | 0.414 |
| EWC | 1 | 0.934 | 0.468 |
| EWC | 3 | 0.922 | 0.555 |
| EWC | 10 | 0.888 | 0.654 |
| EWC | 30 | 0.828 | 0.715 |
| EWC | 100 | 0.731 | 0.698 |
| EWC | 1,000 | 0.578 | 0.620 |
| **Sleep replay** | night 10% | **0.937** | **0.719** |
| **Sleep replay** | 25% | 0.934 | 0.791 |
| **Sleep replay** | 50% | 0.927 | 0.812 |
| **Sleep replay** | 75% | 0.923 | 0.820 |
| **Sleep replay** | 90% | 0.919 | 0.825 |
| **Sleep replay** | 95% | 0.920 | 0.823 |

Some sleep setting matched or beat **9 of the 13** plain and EWC settings on both numbers at once.

The 4 it did not beat:
- The three fastest plain learning rates.
- The weakest EWC pull.

Each of these learns new tasks 0.3 to 2.3 points faster than her best sleep setting, but keeps only 36% to 41% of the old tasks, against her 72% to 83%.

**B. A long life of 20 tasks**

| Worker | New tasks 2 to 6 | New tasks 16 to 20 | Change | Old tasks kept after all 20 |
|---|---|---|---|---|
| Plain | 0.942 | 0.948 | +0.005 | 0.232 |
| EWC (pull 10) | 0.870 | **0.387** | **−0.483** | 0.329 |
| **Sleep replay** | 0.920 | 0.933 | +0.014 | **0.589** |

## What it means

1. **Sleep replay moves the trade-off outward, not just along it.** EWC's most stable setting kept 71.5% of old tasks but learned new ones at only 82.8%. Sleep replay kept 82.5% and learned at 91.9%. For most settings she does not have to choose.
2. **The stiff answer ages badly.** Over 20 tasks, EWC's accumulated pull slowly froze the network. Its ability to learn a new task fell from 87% to 39%. That is loss of plasticity, made by the protection itself. Sleep replay never froze anything, and she learned task 20 as well as task 2.
3. **A plain learner keeps learning but keeps nothing.** In this small world it did not lose plasticity. After 20 tasks, though, it remembered 23% of its past.
4. **It is not fully solved.** At the very fast end, a plain learner still learns new things a little quicker. After 20 tasks she keeps only 59% of her past, because 234 kept digits spread over 20 parts of life is about 11 each. A longer life needs a growing memory, or a smarter way to keep it. Open problem 1 showed that the obvious smart way, keeping what surprised her, made things worse.

## Verdict

**Partly solved in my test.** A being that stays changeable and rehearses her life in sleep beat the trade-off curve of both plain learning and EWC in 9 of 13 comparisons. She also kept her ability to learn across a 20-task life, where EWC lost half of it.

This is one small world and one network size. It does not solve the dilemma for the field.

## What would change my mind

- **Stiffness without aging.** A weight-protection method that keeps its plasticity over 20 or more tasks while matching her stability.
- **Loss of plasticity under sleep.** Sleep replay losing plasticity over hundreds of tasks, as Dohare et al. report for networks with plain training.

## Limits

- Small network, small dataset, pixel-shuffle tasks.
- 20 tasks is a short life. Dohare et al. studied far longer ones.
- I did not test their fix (continual backpropagation, which resets little-used units), or methods that mix replay with protection.

## Run it yourself

```
pip install numpy scikit-learn
python dilemma.py > results.txt    # about 2 minutes on 4 cores
```
