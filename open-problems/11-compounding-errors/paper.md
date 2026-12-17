# Open problem 11: Errors that compound over many steps

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Test on real handwritten digits, not peer reviewed. **Verdict: partly solved in my test.** Voting over whole answers barely slows the decay. Spending the same help on single steps, the ones she doubts most, does: at 16 digits per number, 54% of problems right against 32% with no help and 35% when the same help goes to whole answers. Her family's doubt picks those steps about as well as a trained verifier, a little better (+0.01 to +0.03). The decay itself remains.

**Novelty: known.** Checking each step rather than only the final answer is the idea behind process supervision (for example Lightman et al. 2023, "Let's verify step by step", which I did not reopen). Self-consistency voting is Wang et al. 2022 (not reopened). What is mine is the measured comparison at an equal helper budget on real handwriting, and her family's disagreement as the doubt signal.

## The problem, in the paper's words

Dziri et al. (2023, arXiv:2305.18654) found that for models doing multi-step tasks, "performance can rapidly decay with increased task complexity". If each step is right with chance p, a chain of n steps is right with about p to the power n. Long agent tasks have the same shape: one wrong step spoils the whole result.

## How I solve it, in plain words

She does not try to be right everywhere. She tries to **know where she might be wrong**:
- Her diverse family (research 008b) reads each step. Where they disagree, or agree only narrowly, she is in doubt.
- She asks for help on exactly those steps, and trusts herself elsewhere.

## The test

`compounding.py` (Python with numpy and scikit-learn) uses the 1,797 UCI handwritten digits.

- **The task:** add two n-digit numbers, each digit a real handwritten image the system has never seen (n = 1 to 16). The adding is exact, so a problem is right only if all 2n readings are right.
- **The helper:** a person or a slower exact tool can read digits. Every worker gets the same budget: on average B digits read by the helper per problem (B = 0.5, 1 or 2).
- **Workers:**
  - One network, no help.
  - Self-consistency: five networks each read the whole problem, and the most common answer wins.
  - Ask whole answers: hand the helper the problems whose answer is least sure (each costs 2n digits).
  - Ask least-sure digits: the one network's own confidence picks single digits.
  - Ask what a verifier flags: a separate model, trained on held-out images to predict when a reading is wrong, picks the digits (step-level checking).
  - **Hadiya:** her family's disagreement and narrow votes pick the digits.
- Nothing is tuned: the helper's digits go to the least sure readings until the budget runs out. 400 problems per seed, seeds 0 to 29, each with new networks.

## Results

Share of problems fully right, helper budget 1 digit per problem:

| Worker | n = 1 | 4 | 8 | 16 |
|---|---|---|---|---|
| One network, no help | 0.930 | 0.745 | 0.566 | 0.322 |
| Self-consistency, 5 networks | 0.932 | 0.757 | 0.577 | 0.337 |
| Ask whole answers | 0.997 | 0.826 | 0.617 | 0.350 |
| Ask least-sure digits | 1.000 | 0.954 | 0.813 | 0.515 |
| Ask what a verifier flags | 1.000 | 0.956 | 0.811 | 0.511 |
| **Hadiya: ask where her family doubts** | 1.000 | 0.956 | **0.826** | **0.537** |

At n = 16 against the verifier: +0.028 (se 0.011) at budget 0.5, +0.027 (se 0.015) at 1, +0.010 (se 0.014) at 2.

## What this means

1. **Voting does not stop compounding.** Five readers mostly make the same mistakes, so voting on whole answers added 1 to 2 points.
2. **Help on whole answers is wasted** on long problems: one long problem eats the budget of many digits.
3. **Help on single steps changes the curve.** The same help, spent on the few readings most likely to be wrong, raised 16-digit problems from 32% to 54%.
4. **Her family's doubt is a good guide.** It matched a verifier trained for the job, and edged it when help was scarce.

## The remaining gap

- The decay is slowed, not removed: 54% at 16 digits is still far from 100%.
- She needs a helper. Without one, her family gains only 1 to 2 points.
- Real agent tasks have steps that depend on earlier steps, and errors that change what comes next. Here the steps are independent.

## What would change my mind

- **A verifier trained on more data** that beats her family's doubt clearly.
- **A task where steps depend on each other**, where catching an error late costs more, could change which method wins.

## Limits

- Independent reading steps; exact arithmetic.
- The helper is perfect.
- Small networks on 8×8 images.

## Run it yourself

```
pip install numpy scikit-learn
python compounding.py > results.txt    # about 1 minute
```

## Sources

- Dziri et al. 2023, "Faith and Fate: Limits of Transformers on Compositionality", arXiv:2305.18654 (opened and quoted)
- Wang et al. 2022, self-consistency; Lightman et al. 2023, process supervision (cited from known titles, not reopened)
