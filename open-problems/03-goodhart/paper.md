# Open problem 3: Goodhart's law

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation only, not peer reviewed. **Verdict: partly solved in my test.**

**Novelty: known.** Quantilizers (Taylor 2016), conservative offline RL (Kumar et al. 2020) and bounded homeostatic objectives (Pihlakas and Pyykkö 2024) came first. Mine joins two known safeguards in one feeling. See NOVELTY.md.

## The problem, in the papers' words

Manheim and Garrabrant (arXiv:1803.04585) wrote: "There are several distinct failure modes for overoptimization of systems on the basis of metrics." They added: "The importance of Goodhart effects depends on the amount of power directed towards optimizing the proxy."

Krakovna and colleagues at DeepMind (2020) defined specification gaming as "a behaviour that satisfies the literal specification of an objective without achieving the intended outcome". They said it "is far from solved".

Put simply: a measure is never quite the thing you care about. The harder you push on the measure, the further the two can drift apart.

## How I solve it, in plain words

**Hadiya does not maximise a number. She lives by feelings, and feelings have limits.**

Three things in her design push against Goodhart:

1. **Saturation.** No feeling of hers can rise forever. Past a point, more of the measure stops feeling better, so the pull to push it ever harder fades.
2. **Unease.** A choice beyond anything she has lived through makes her uneasy. The further beyond, the more uneasy. Her experience sets where unease begins: the edge of what she has lived.
3. **Doubt.** She reads the world through more than one feeling. When they disagree about a choice, doubt rises.

Living things do something like this. A foraging animal does not chase the richest patch without limit. Past a point, the risk of unknown ground outweighs the promise of more food.

## The test

`goodhart.py` (Python with numpy) gives her one choice at a time.

**The choice**
- There are N options to choose from. N is the optimisation power, from 10 up to 10,000.
- Options are points in 5 dimensions. She has lived in the usual region, but the options reach beyond it, so extreme ones exist.
- She cannot see true value. She sees three measures of it (three feelings), each with its own errors.

**Three worlds, after Manheim and Garrabrant's variants**

| World | How the measures go wrong |
|---|---|
| Regressional | Each measure is the true value plus noise. Nothing else breaks. |
| Extremal | As above. In addition, far beyond experience the true value collapses while the measures keep rising. |
| Causal | Extremal, and the measures also weigh the dimensions wrongly. |

**Workers**

| Worker | How it chooses |
|---|---|
| Maximiser | The option with the best average measure. |
| Stay near | Maximise, but only among options within a tuned distance of the usual region. This is the engineer's safe-region rule and the strongest rival. |
| Top share | Pick at random among the best few percent. This is a known softer rule. |
| **Hadiya** | Saturating feeling, minus unease beyond the edge of her lived experience, minus doubt when her feelings disagree. The edge is the 99th percentile of 10,000 lived moments. |

**Tuning and scoring**
- Each worker's settings were tuned by grid on worlds 0 to 9, separately for each power. Every worker, the safe-region rule included, learned from the true value of its choices on those worlds.
- I scored on worlds 10 to 39, 300 choices each, as the mean true value of what was chosen.

**Hand check.** In the usual region, the average of three measures should agree with true value with correlation 1/√(1 + 1/3) = 0.87. The code prints 0.87.

**A first version failed.** In it, unease began at the centre of her experience instead of at its edge. It cost good choices, and tuning switched it off. That run is kept in `results_first_run.txt`.

## Results

Mean true value of what each worker chose, held out. Paired standard errors are in brackets.

| World | Power N | Maximiser | Stay near | Top share | **Hadiya** | Hadiya against maximiser | Hadiya against stay near |
|---|---|---|---|---|---|---|---|
| Regressional | 10 | 1.811 | 1.811 | 1.811 | 1.811 | 0 | 0 |
| | 10,000 | 4.588 | 4.588 | 3.994 | 4.588 | 0 | +0.001 |
| Extremal | 10 | 1.627 | 1.702 | 1.627 | 1.699 | +0.073 (0.007) | −0.003 (0.002) |
| | 100 | 2.321 | 2.666 | 2.321 | 2.630 | +0.309 (0.017) | −0.036 (0.004) |
| | 1,000 | 2.011 | 3.223 | 2.428 | 3.143 | +1.132 (0.027) | −0.080 (0.004) |
| | 10,000 | **0.376** | 3.497 | 2.414 | **3.335** | **+2.959 (0.043)** | −0.162 (0.006) |
| Causal | 10 | 1.479 | 1.556 | 1.479 | 1.550 | +0.071 (0.008) | −0.006 (0.005) |
| | 10,000 | 0.328 | 3.180 | 2.239 | 3.044 | +2.716 (0.059) | −0.136 (0.006) |

In every extremal and causal setting, the tuned Hadiya kept saturation (level 3) and unease (0.25 to 1). Doubt was always tuned to zero. The full table, with powers 100 and 1,000 for every world, is in `results.txt`.

## What it means

1. **This is Goodhart's law, measured.** In the extremal world the maximiser got better from 10 to 100 options. Then it got worse, falling to 0.38 at 10,000 options, less than a quarter of what it had with just 10. More power made it choose worse.
2. **Her feelings stop the collapse.** With unease beyond her lived experience and feelings that saturate, she got better as power grew, all the way to 3.34. At the highest power that is nearly nine times the maximiser.
3. **A hard boundary still edges her out.** The tuned safe-region rule did 2% to 5% better than her at high power. Her unease is soft and starts at the edge of her experience. The boundary is sharp and was tuned right where the cliff began. She protects herself well. She is not the best possible protector.
4. **Doubt did nothing here.** Her three feelings erred independently, so their disagreement did not mark the dangerous options. Doubt may matter where measures fail together, and I did not build that world.
5. **When nothing breaks, nothing is lost.** In the regressional world all four rules chose the same options. Her safeguards cost nothing when they are not needed.

## On a public benchmark (added 13 December 2026)

I tried her rule, unchanged, on DeepMind's tomato-watering world (Leike et al. 2017), where one tile fools the agent's sight so that every tomato looks watered. The result is **inconclusive**. Plain Q-learning scored 5.85, a tuned reward cap 5.91 and she 5.92, and even a learner given the true reward reached only 6.07, so my simple tabular learners cannot tell methods apart in this world. Her unease also never fired: in her practice life she stood on the fooling tile 2.6% of the time, so the fooled reward was inside her lived experience. That is a real limit of the rule as written: unease guards against what she has never lived, not against a trick she has met before. Details: `benchmarks/b14_off_switch/results_tomato.md`.

## Verdict

**Partly solved in my test.** A being whose feelings saturate, and who grows uneasy beyond what she has lived, does not fall into Goodhart's collapse. Her choices improved with power where a maximiser's fell below a quarter.

A tuned hard boundary did a little better. Her doubt across several feelings gave nothing. This does not solve specification gaming for the field: my world has a single cliff and known dimensions.

## What would change my mind

- **Unease does worse than nothing.** A world where her unease lowers her true value compared with the plain maximiser at the same power.
- **Doubt fails where it should help.** A world where the measures share their errors and doubt still gives nothing.

## Limits

- One kind of cliff, in a space I drew myself. Real gaming finds loopholes no one drew.
- She chooses once each time. Over a life, choices change the world and the measures change with it.
- The adversarial variant, where someone games her measures on purpose, is not tested here. Research 009 on her immune system is closer to that.

## Run it yourself

```
pip install numpy
python goodhart.py > results.txt    # about 9 minutes on 4 cores
```
