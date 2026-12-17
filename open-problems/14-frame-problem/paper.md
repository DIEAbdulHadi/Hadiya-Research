# Open problem 14: The frame problem, in practice

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved in my test.** (Section 14b improves her learning further.) By remembering what each kind of act really changed in her own life, side effects included, and checking first the facts most likely to be wrong now, she keeps fewer wrong beliefs than checking the oldest facts first: 2.7% against 3.7% wrong at 10 checks per step, and 1.2% against 2.1% at 20. Being told the true side effects would halve her errors again, so her learning still has room to grow.

**Novelty: known.** Learning what actions change (learning action models) and spending sensing where beliefs are most likely stale are both studied ideas. I did not reopen those papers. What is mine is the test against the plain answers at an equal number of checks.

## The problem, in the paper's words

McCarthy and Hayes (1969, "Some philosophical problems from the standpoint of artificial intelligence") raised what became known as the frame problem: how a reasoner can know what does **not** change when it acts, without listing every non-effect. The classic answer is inertia: assume nothing changes except an act's stated effects. But real acts have side effects nobody listed, and the world changes by itself.

## How I solve it, in plain words

She does not list what her acts leave alone. She **remembers what they actually changed**. Every time she checks a fact, she learns which of the acts she did since the last check might have changed it. Over her life this builds a footprint for each kind of act, side effects included. Then she spends her checks where a change is most likely: facts touched by acts with large footprints, or not checked for a long time.

## The test

`frame.py` (Python with numpy).
- 500 true-or-false facts and 30 kinds of act. Each kind has 2 stated effects and 0 to 5 unlisted side effects, each flipping with chance 0.3 when the act is done. Facts also flip by themselves, 1 in 2,000 per step.
- Each step she does one act, then may check B facts (B = 5, 10 or 20). Every worker applies the stated effects and spends exactly B checks.
- **Workers:** inertia plus random checks; checking the oldest facts first (round robin, the plain strong answer); Hadiya, with remembered footprints; and a ceiling told the true side-effect chances.
- 5,000 steps. Her one setting (how likely she assumes an untested act is to touch a fact) is tuned on seeds 0 to 9; scores are on seeds 10 to 39.

## Results

Share of her 500 beliefs that are wrong, on average:

| Checks per step | Inertia + random | Oldest first | **Hadiya** | Told the truth (ceiling) |
|---|---|---|---|---|
| 5 | 0.085 | 0.061 | **0.052** (−0.009, se 0.0002) | 0.036 |
| 10 | 0.055 | 0.037 | **0.027** (−0.010, se 0.0002) | 0.014 |
| 20 | 0.034 | 0.021 | **0.012** (−0.009, se 0.0002) | 0.006 |

## What this means

1. **Inertia alone is the worst.** Unlisted side effects and drift leave many beliefs wrong.
2. **Her own record of what acts really do helps at every budget,** cutting wrong beliefs by 14% to 44% against oldest-first.
3. **She learns slowly.** When a fact is checked after several acts, she cannot tell which act changed it, so her footprints stay blurred. The ceiling shows how much is left.

## 14b. Working out which act caused a change

Her first version shared the blame for a change equally among all the acts done since she last checked a fact. In the second version she gives each act blame in proportion to how likely her memory already says it was to cause it, and she may also spend some checks on facts she checked only a step ago, where just one act could be to blame. Both choices were tuned like everything else.

| Checks per step | First version | **Blame by likely cause** | Told the truth (ceiling) |
|---|---|---|---|
| 5 | 0.0523 | 0.0522 | 0.0364 |
| 10 | 0.0274 | **0.0234** | 0.0137 |
| 20 | 0.0116 | **0.0088** | 0.0063 |

Blaming by likely cause helped at 10 and 20 checks, closing about 30 to 45% of what was left between her first version and the ceiling. Spending checks on clean probes was never chosen: the checks were worth more where change was likely. At 5 checks she checks too little to learn either way.

## The remaining gap

- She needs about twice as many checks as a being who knew the true side effects.
- In this world each act's side effects are fixed. Effects that depend on circumstances would be harder to learn.
- The deeper, logical frame problem (writing down what does not change, in a reasoner's language) is not touched here. This is only the practical part: what to re-check.

## What would change my mind

- **A learner that untangles which act caused a change** (for example by checking right after rare acts) closing the gap to the ceiling would show her blurred memory is the weak point.

## Run it yourself

```
pip install numpy
python frame.py > results.txt    # about 6 minutes on 4 cores (results_14a.txt is the run before 14b)
```

## Sources

- McCarthy, J. and Hayes, P. J. (1969), "Some philosophical problems from the standpoint of artificial intelligence", *Machine Intelligence 4* (cited from its known title; not reopened for this test)
