# Open problem 5: Curiosity and the noisy TV

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation only, not peer reviewed. **Verdict: solved in my test, in a small world.**

**Novelty: unsure, narrowly new.** Graves et al. (2017) measure progress on fresh samples. Oudeyer et al. (2007) use recent errors. Measuring on a fixed, held-out set of remembered moments was not found in this search. The probe moments must never be trained on; in my code they are not. See NOVELTY.md.

## The problem, in the paper's words

Oudeyer, Kaplan and Hafner, *Intrinsic Motivation Systems for Autonomous Mental Development* (*IEEE Transactions on Evolutionary Computation*, 2007), asked: "Can a machine be endowed with such an intrinsic motivation system?" They added that "this crucial issue is still largely underinvestigated."

A drive that seeks what is new or surprising gets stuck on things it can never learn, such as pure noise. This is the "noisy TV" trap. Their answer was to seek **learning progress**: go where your prediction error has been falling fastest.

## How I solve it, in plain words

**She measures her progress against her own memories.**

She keeps a few remembered moments from each part of her world. Now and then she checks whether she now predicts those same moments better than before. Fresh noise can look like progress, because a run of easy samples makes the error drop. Fixed memories cannot be fooled that way. Her feeling of progress is a slow level, smoothed over many checks.

A young animal does something similar when it practises. It returns to the same skill and finds whether it is getting better at that, not at whatever happened last.

## The test

`curiosity.py` (Python 3, standard library only) gives her four zones she can attend to. Each zone gives a number x and a value y to predict.

| Zone | What it is |
|---|---|
| Known | Already learned. |
| Learnable | A smooth curve with a little noise. |
| Noise | Pure noise: the noisy TV. In a second run the TV "changes channel", and its noise level jumps between 0.3 and 1.5. |
| Too hard | A curve too wiggly for her small predictor. |

Each zone has its own small predictor. Each step she picks a zone, with 10% of picks made at random.

**Workers**
- **Random:** picks any zone.
- **Seek surprise:** picks the zone with the biggest recent error.
- **Seek progress:** picks the zone whose recent errors dropped most, over a tuned window. This is Oudeyer et al.'s answer.
- **Progress on her own memories:** checks 20 remembered moments per zone. How often she checks and how smooth the feeling is were both tuned.

**Tuning and scoring**
- Settings were tuned on seeds 0 to 9 and scored on 10 to 39.
- The score is the error left on the learnable zone after 1,500 steps.
- I also recorded how her time was split between the noise and the learnable zone.

**Ranges.** Tuned settings stopped at the edges of their ranges three times, so I widened the ranges twice. The first run is kept in `results_first_run.txt`. In the last run, her smoothing again chose the top of its range. Her error was already at the level reached by spending all 3,000 steps on the learnable zone (0.0029), so no further setting could do better.

## Results

| Worker | Error left | Against seek progress | Time on noise | Time on the learnable zone |
|---|---|---|---|---|
| **Steady noisy TV** | | | | |
| Random | 0.0058 | +0.0021 (se 0.0002) | 25% | 25% |
| Seek surprise | 0.0196 | +0.0159 (se 0.0005) | **68%** | 3% |
| Seek progress | 0.0037 | | 3% | 40% |
| **Progress on her memories** | **0.0029** | **−0.0009 (se 0.0001)** | 6% | **84%** |
| **TV that changes channel** | | | | |
| Random | 0.0058 | +0.0019 (se 0.0002) | 25% | 25% |
| Seek surprise | 0.0187 | +0.0148 (se 0.0006) | 32% | 3% |
| Seek progress | 0.0039 | | 3% | 40% |
| **Progress on her memories** | **0.0029** | **−0.0010 (se 0.0001)** | 4% | **89%** |

**Hand check.** Spending all 3,000 steps on the learnable zone leaves an error of 0.0029. The noise floor is 0.0025.

## What it means

1. **The trap is real.** Seeking surprise spent 68% of its life watching the noisy TV and learned the learnable zone worst of all.
2. **Seeking progress escapes it, as Oudeyer et al. showed.** But it needed a very long window (400 steps) to tell noise from progress. It spread its time, giving only 40% to the zone it could learn.
3. **Checking progress on her own memories did best.** She spent 84% to 89% of her time where learning was possible and reached the error of a learner that spent all its time there. Even with a TV that changes channel, her fixed memories were not fooled.
4. **This links three of my results.** She keeps varied memories (open problem 1), rehearses them (open problem 2), and now measures her own growth against them. One store of lived moments does all three jobs.

## Verdict

**Solved in my test, in a small world.** A being that measures progress against her own remembered moments avoided the noisy TV and learned as well as possible here. She beat the published learning-progress answer.

This world has four zones and a tiny predictor. It does not show the same holds in rich worlds with many zones that change.

## What would change my mind

- **A world that drifts.** If the learnable zone's rule changes, her old memories become stale and would mislead her. She must then refresh them, as open problem 1's varied keeping would.
- **Heavy memory cost.** If remembered moments cost so much energy that checking them is not worth it (research 026).

## Limits

- Four zones, one small predictor each, and 1,500 steps.
- The learnable zone is easy. Its error reaches the noise floor quickly, so the differences are small in absolute terms.
- Her remembered moments were drawn once, at the start.

## Run it yourself

```
python curiosity.py > results.txt    # under a minute
```
