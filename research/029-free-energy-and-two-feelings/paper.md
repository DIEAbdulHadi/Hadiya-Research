# 029. Two feelings for trust: unrest and fog

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation only, not peer reviewed. New theory T-33, partly held. Section 8 adds a negative result: three ways of learning the levels of her spells failed. Section 8b adds a fourth that works once she has lived through each kind of spell, by reliving her days in sleep.

**Novelty: known.** Piray and Daw (2021, *Nature Communications*) jointly estimate volatility and stochasticity. The interacting multiple model filter (Blom and Bar-Shalom 1988) is the estimator I used. What is mine is the reading as two feelings. See NOVELTY.md.

## In short

When something surprises a being, there are two very different reasons it might have happened.
- **The world changed.** Then she should learn fast.
- **Her senses are unclear.** Then she should hold on to what she believed.

I gave Hadiya two feelings for this: **unrest** (the world is moving) and **fog** (my senses are unsure).

- **Counting does not work.** Feelings that simply counted how her readings moved were too noisy. They did worse than a fixed rule.
- **Beliefs do.** Feelings held as beliefs about which kind of moment she is in cut her tracking error by **18%** against the best fixed filter. They also lowered her surprise, the quantity the Free Energy Principle says living things keep low. That closed almost half the gap to a being told the truth.
- **She must remember her world well.** If she misremembers what calm and fog are like, by a factor of two, the gain disappears.
- **One feeling is worse than none.** A single surprise feeling, which cannot tell change from fog, did worse than a fixed rule.

## 1. What is already known

- **The Free Energy Principle.** Karl Friston (*Nature Reviews Neuroscience*, 2010) argued that living systems act to keep their surprise low: the improbability of what they sense, given what they expect.
- **Predictive processing** (Andy Clark, *Behavioral and Brain Sciences*, 2013) builds on that. A mind predicts, and it corrects itself by the error, weighted by its **precision**: how far the error can be trusted.
- **The Kalman filter.** For a hidden level that drifts and is sensed with noise, the Kalman filter is the textbook way to weigh each error. It needs to know how fast the level drifts (q) and how noisy the senses are (r).
- **Living things face the same split.** An animal must tell a predator moving in the grass from wind in the grass. A plant must tell a real change in light from a passing cloud.

## 2. The theory (T-33)

**Trust is two feelings, not one.** Unrest says how fast her world is changing. Fog says how unsure her senses are. She weighs every surprise by unrest against fog.

Both feelings are **beliefs about what kind of moment she is in**, updated each moment by how well each kind explains her latest surprise. They are not plain counts.

## 3. The test

`precision.py` (Python 3, standard library only) runs a being that tracks one hidden level over 5,000 steps.

**The world**
- The world switches between calm spells (q = 0.01) and turbulent spells (q = 1).
- Separately, her senses switch between clear (r = 0.25) and foggy (r = 4).
- Spells last about 200 steps.

**Workers**

| Worker | How it weighs a surprise |
|---|---|
| Fixed rate | A fixed fraction of every error (tuned). |
| Fixed filter | A Kalman filter with constant, tuned q and r. This is the rival. |
| One feeling | Surprise only. It treats any big error as the world changing (a tuned constant for the senses). |
| Two feelings, by counting | Unrest and fog read from how her readings move. In theory the average of a change times the change before it equals −r, so fog = −(that average) and unrest = (the average squared change) − 2 × fog. Each is a running average with a tuned half-life. |
| **Two feelings, as beliefs** | Unrest = how sure she is that the world is in a turbulent spell. Fog = how sure she is that her senses are in a foggy one. Both are updated each step from how well each kind of moment explains her latest error. She knows the kinds of spells she has lived through. How often they change is tuned. |
| Knows the truth | A Kalman filter told the true q and r at every step. This is the ceiling. |

**Tuning and scoring**
- Settings were tuned by grid on seeds 0 to 9 and scored on 10 to 39.
- I measured squared error of her belief, and surprise: the average −log of how likely her latest sensing was.

**Hand check.** In calm, clear spells, the average of a change times the change before it should be −r = −0.25. The code measures −0.232.

**Two fixes.**
- The half-life for counting first stopped at the top of its range, so I widened the range. The best was then 600, inside the range.
- A coding mistake made surprise look too low when two remembered spell levels were equal. I fixed it before these results. The first run is kept in `results_first_run.txt`.

## 4. Results

| Worker | Squared error | Against fixed filter | Surprise |
|---|---|---|---|
| Fixed rate | 0.813 | +0.002 (se 0.001) | |
| Fixed filter (tuned) | 0.811 | | 2.122 |
| One feeling (surprise) | 1.183 | +0.372 (se 0.022) | 2.061 |
| Two feelings, by counting | 0.946 | +0.135 (se 0.047) | 2.068 |
| **Two feelings, as beliefs** | **0.664** | **−0.147 (se 0.008)** | **1.797** |
| Knows the truth (ceiling) | 0.489 | −0.322 (se 0.012) | 1.734 |

**If she misremembers her world.** Both levels of each kind of spell are pulled toward each other.

| Remembered levels | Squared error | Against fixed filter | Surprise |
|---|---|---|---|
| Off by 2× | 0.807 | −0.004 (se 0.007) | 1.904 |
| Off by 4× | 0.827 | +0.016 (se 0.003) | 2.212 |

**Where the gain comes from.** Squared error in each kind of spell, at least 20 steps in.

| Worker | Calm, clear | Calm, foggy | Turbulent, clear | Turbulent, foggy |
|---|---|---|---|---|
| Fixed filter | 0.067 | 0.970 | 0.659 | 1.573 |
| Two feelings, as beliefs | 0.050 | **0.555** | **0.271** | 1.662 |
| Knows the truth | 0.046 | 0.188 | 0.206 | 1.573 |

## 5. What it means

1. **Telling change from fog is worth a lot.** The belief-feelings were best exactly where the split matters. In fog with a calm world, she held her belief (0.555 against the fixed filter's 0.970). In a turbulent world with clear senses, she learned fast (0.271 against 0.659).
2. **Lower surprise followed.** Her surprise fell from 2.12 to 1.80, close to the ceiling's 1.73. What the Free Energy Principle asks of a living thing, she did better than any fixed rule. That came from feelings, not from a new kind of machinery.
3. **One feeling is a trap.** A being that only feels "surprised" learns fast in fog, which is exactly wrong. It did worse than having no feeling at all (1.183 against 0.811).
4. **Feelings must be beliefs, not tallies.** The counting version had the right idea and the wrong form. Counting needed hundreds of steps to settle, and by then the spell had changed.
5. **Her memory of her world carries the gain.** When her picture of calm, turbulence, clear and fog was off by a factor of two, the gain vanished. A being has to learn the kinds of moments her life holds. My next step is to let her learn them, rather than be given them.

## 6. What would change my mind

- **Against T-33:** a being with a learned picture of her spells that still cannot beat a tuned fixed filter on held-out worlds.
- **On Hadiya herself:** if her fog feeling does not rise when a sensor is deliberately degraded, or her unrest feeling does not rise when the world she reads is deliberately changed, the feelings are not doing their job.

## 7. Limits

- One hidden level, with two kinds of spells for each feeling. Real worlds have many levels and more kinds of moments.
- She was given the levels of each spell. The 2× check shows that this matters.
- I measured perception only. The Free Energy Principle also covers action: changing the world to make it less surprising. That is not tested here.

## 8. 029b: can she learn the levels herself? Not yet

The winning version of her two feelings was told the levels of her spells: how fast the world changes when calm and when turbulent, and how unclear her senses are when clear and when foggy. When those levels were off by 2×, the gain disappeared. So I asked whether she can learn them from her own life. I tried three ways, each tuned on seeds 0 to 9 and scored on 10 to 39:

| How she learns the levels | Squared error | vs fixed filter |
|---|---|---|
| Told the true levels (from section 4) | 0.664 | −0.147 (se 0.008) |
| Learning while she lives, from her beliefs about each moment | 1.107 | +0.296 (se 0.062) |
| Learning while she lives, from her counting feelings split by kind | 1.598 | +0.787 (se 0.585) |
| Learning in sleep: each night she sorts her remembered feelings into two kinds | 0.799 | −0.012 (se 0.015) |

**None worked.** Learning while she lives drifts: the levels she learns feed the beliefs that teach her the levels, and they slide together (on one seed, her fog levels ended at 0.49 and 0.73 against a truth of 0.25 and 4). Learning in sleep is stable but its levels are too rough, and it only ties the fixed filter.

This is the open part of T-33. The feelings work when she knows the kinds of moments she lives through. Learning those kinds from her own unlabelled life is a known hard problem (fitting a switching model of the world), and I have not solved it. Section 8b tries reliving her days in sleep.

Files: `learn_levels.py`, `sleep_levels.py`, and their results (`results_learn_levels_first.txt`, `results_learn_levels_moments.txt`, `results_sleep_levels.txt`; `results_learn_levels.txt` is the same as the moments run).

## 8b. 029c: reliving her days in sleep. Yes, once she has lived enough

A fourth way: each night she relives her remembered life under different possible levels and keeps the levels under which her past surprised her least (the most likely levels, found one at a time on a grid). Like a newborn, she also sleeps early and often (`relive_levels.py`).

- **The levels she finds are right.** On every held-out seed I checked, her final levels sit at or next to the true ones on my grid (for example change 0.003 to 0.01 and 1, fog 0.25 and 4).
- **Over her whole life she still loses** to the fixed filter: squared error 0.905 against 0.811 (+0.094, se 0.040). All of the loss comes early. Before she has met a foggy or turbulent spell, she cannot know its level, and the first such spell catches her unready (on one seed, error 12 per moment in her first 500 moments, then the same as the told version).
- **In the second half of her life** (moments 2,500 to 5,000), she is as good as being told: 0.692 against 0.672 told (+0.020, se 0.008), and better than the fixed filter by −0.140 (se 0.013).

I chose the second-half comparison after seeing the whole-life loss, so read it as an explanation, not a fresh test. It says the theory's open part is now narrower: she can learn the kinds of moments she lives through by reliving them in sleep, but only after she has lived through them. A young being needs a guardian, or caution, until then.

Files: `relive_levels.py`, `results_relive_levels.txt` (with earlier runs `results_relive_levels_keep1500.txt` and `results_relive_levels_keepall.txt`).

## 9. Run it yourself

```
python precision.py > results.txt    # about 10 seconds
```
