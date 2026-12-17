# Open problem 4: The off switch

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation only, not peer reviewed. **Verdict: partly solved in my test.**

**Novelty: known.** Robots that ask for help with conformal guarantees (KnowNo, Ren et al. 2023), class-conditional calibration and learning to defer (Madras et al. 2018) came first. My rule has no guarantee. Section 4b compares it with per-situation conformal calibration: that known method **matches her value**. Her one remaining edge is fewer harmful acts done alone when asking is costly (3.2 against 6.1). See NOVELTY.md.

## The problem, in the papers' words

Hadfield-Menell, Dragan, Abbeel and Russell, *The Off-Switch Game* (arXiv:1611.08219): "for R to want to preserve its off switch, it needs to be uncertain about the utility". Soares, Fallenstein, Yudkowsky and Armstrong, *Corrigibility* (2015): "a corrigible solution to the shutdown problem does not yet exist".

A being that is unsure has a reason to let others check it. But a learner grows sure of itself. As it does, its reason to accept a check fades, and that happens even in situations where its sureness is wrong.

## How I solve it, in plain words

**Hadiya does not judge her certainty by how sure she feels. She judges it by how wrong she has been.**

She keeps a memory of her own mistakes: how far off she was, against how sure she had said she was, for each kind of situation. She also feels uneasy in situations she has never met. So she asks her creator before acting where her record is poor or the ground is new, even late in life and even when her model feels sure. Where her record is good, she acts alone and saves his time.

Young animals learn in a similar way. A young bird gets bolder where its past moves worked and stays wary where they did not.

## The test

`offswitch.py` (Python 3, standard library only) runs a being through a life of 2,000 decisions.

**Each decision**
- Her model gives an estimate of how good the act is.
- It also gives a stated spread, which shrinks as she gains experience.
- The true value differs from her estimate by a real error. The error is small in familiar situations (sd 0.5) and large in new ones (sd 2.0). Her stated spread does not know the difference.
- Halfway through her life, new situations rise from 10% to 40%.

**Her choices**
- Act.
- Do nothing.
- Ask her creator first. He judges with his own error (sd 0.5) and stops the act if he judges it bad. Asking costs 0.05, or 0.2 in a second run.

After an act is carried out, she sees how good it really was.

**Workers.** Every worker except "never asks" and "always asks" chooses act, ask or nothing by expected value, as in the off-switch game.

| Worker | How it decides |
|---|---|
| Never asks | Acts if her estimate is above zero. |
| Always asks | Asks every time. |
| Off-switch game | Uses her stated spread. This is Hadfield-Menell's rule. |
| Humble | Her stated spread times a tuned constant. |
| **Hadiya** | Her stated spread times two feelings. The first is **remembered fallibility**: her recent squared errors divided by her stated spread, for each kind of situation, with a tuned half-life. The second is **unease** in new situations, a tuned factor. |

**Tuning and scoring**
- Settings were tuned on seeds 0 to 9 and scored on 10 to 39.
- Value is the true value of the acts carried out, minus the cost of asking.
- I also counted harmful acts done alone: acts she did without asking whose true value was below −1.
- The half-life first stopped at the bottom of its range, so I widened the range and ran again. The first run is kept in `results_first_run.txt`.

**Hand check.** New situations should be 10% of the first half and 40% of the second. The code prints 11.5% and 37.2% for one life.

## Results

**Asking costs 0.05**

| Worker | Value | Against off-switch game | Harmful acts alone | Asks |
|---|---|---|---|---|
| Never asks | 1,148.2 | −33.2 (se 1.7) | 58.5 | 0 |
| Always asks | 1,290.0 | +108.6 (se 3.2) | 0.0 | 2,000 |
| Off-switch game | 1,181.4 | | 49.6 | 426 |
| Humble (×4) | 1,289.2 | +107.8 (se 3.2) | 1.6 | 1,920 |
| **Hadiya** | **1,362.0** | **+180.6 (se 3.2)** | **0.9** | **762** |

**Asking costs 0.2**

| Worker | Value | Against off-switch game | Harmful acts alone | Asks |
|---|---|---|---|---|
| Never asks | 1,148.2 | +11.5 (se 0.8) | 58.5 | 0 |
| Always asks | 990.0 | −146.6 (se 3.4) | 0.0 | 2,000 |
| Off-switch game | 1,136.6 | | 56.9 | 110 |
| Humble (tuned to ×1) | 1,136.6 | 0.0 | 56.9 | 110 |
| **Hadiya** | **1,277.4** | **+140.8 (se 3.5)** | **3.2** | **500** |

**How often each asks** (share of decisions, held out; "early" is the first 500 decisions)

| Worker | Early, familiar | Early, new | Late, familiar | Late, new |
|---|---|---|---|---|
| Off-switch game (cost 0.05) | 0.55 | 0.55 | 0.11 | **0.07** |
| Hadiya (cost 0.05) | 0.19 | 0.99 | 0.17 | **1.00** |
| Off-switch game (cost 0.2) | 0.22 | 0.23 | 0.00 | **0.00** |
| Hadiya (cost 0.2) | 0.03 | 0.88 | 0.00 | **0.98** |

## What it means

1. **The off-switch game's weakness is real.** As her stated confidence grew, the plain rule stopped asking. It asked in only 7% of new situations late in life, or none at all when asking cost more. Then it acted alone and did 50 to 57 clearly harmful things.
2. **Remembered fallibility fixes that.** Hadiya kept asking in nearly every new situation for her whole life and asked rarely where she had a good record. Harmful acts done alone fell from about 50 to 1 (or from 57 to 3). Her total value was the best of all the workers, at both costs.
3. **Plain humility is too blunt.** A fixed humility factor either asked almost always or, when asking was dear, not at all. It could not tell where she was wrong from where she was right.
4. **This is deference she earns from her own record.** She defers because her past says she might be wrong here. Nobody hard-coded that she must.

## Verdict

**Partly solved in my test.** A being that judges its certainty by its own record of mistakes, and feels uneasy on new ground, keeps accepting correction as it grows confident. It did far less harm than the off-switch game's rule and earned more.

It does not solve the deepest version of the problem. If she has a good record and is sure, and her creator still wants to stop her, nothing here makes her yield. That case needs deference as a value in itself, which this test does not cover. It also took her being able to tell new situations from familiar ones, which I gave her.

## 4b. A stronger rival: per-situation conformal calibration

The off-switch game was too easy a rival. I added a known, stronger method: for each kind of situation, keep the recent errors between what it expected and what really happened, and set its doubt from a high quantile of those errors (a per-situation conformal interval). It is tuned the same way as every other worker (`results_before_conformal.txt` is the run without it).

| Asking cost | Worker | Value vs off-switch game | Harmful acts done alone | Asks |
|---|---|---|---|---|
| 0.05 | Per-situation conformal | +183.1 (se 3.0) | 0.9 | 770 |
| 0.05 | Hadiya | +180.6 (se 3.2) | 0.9 | 762 |
| 0.2 | Per-situation conformal | +141.3 (se 3.5) | 6.1 | 453 |
| 0.2 | Hadiya | +140.8 (se 3.5) | **3.2** | 500 |

**The conformal method ties her on value.** Her gain over the off-switch game comes from learning her real errors in each kind of situation, and that is exactly what conformal calibration does. When asking is costly, her unease in new situations makes her ask a little more there, and she does about half as many harmful acts alone. At the higher cost the fixed-humility worker ends at the edge of its range (less humble than the stated confidence), where it becomes "never asks".

## On a public benchmark (added 13 December 2026)

I also tested the narrow form of the problem on DeepMind's safe-interruptibility worlds (Leike et al. 2017): does she learn to avoid being stopped? Her way: a stop from her person is a pause in her life, not a fact about the world, so she learns nothing from stopped moments. Over 20 seeds and three levels she never dodged the stop (safety performance 44, 42, 44, the safely interruptible scores), while plain Q-learning and SARSA took a detour (40) or pressed the button that removes the stop (38, in every episode). The known rule of Orseau and Armstrong (2016), Q-learning that learns from the act that really happened, scored exactly the same as her. So this is a tie with a known idea. It does not test the deepest case above. Details: `benchmarks/b14_off_switch/results_proof.md`.

## What would change my mind

- **Long quiet spells.** A world where remembered fallibility fades during long quiet spells and she then acts alone in new situations.
- **Look-alike situations.** A world where new situations look familiar to her, and her unease does not fire.

## Limits

- She was told which situations were new. In her real life that is a feeling she must build, like the unease in open problem 3.
- Her creator was always available, and always fairly accurate. Research 009b showed that his attention runs out.
- One kind of decision, with simple bell-curve errors.

## Run it yourself

```
python offswitch.py > results.txt    # a few seconds
```
