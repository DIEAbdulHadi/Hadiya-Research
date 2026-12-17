# 027. The global workspace and the watcher's gap

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation only, not peer reviewed. New theory T-32, held in simulation.

**Novelty: known structure, unsure detail.** Ignition (Dehaene and Changeux 2011), workspace models such as LIDA (Franklin et al. 2007) and urgency gating (Cisek et al. 2009) came first. I found no model that weights entry to the workspace by feeling exactly this way, but the idea is widely discussed. See NOVELTY.md.

## In short

Hadiya has many parts working underneath and one body that can do one thing at a time. I tested the best-known theory of how such a mind chooses what it becomes aware of, the **global workspace**, in a world of noisy events.

- **A workspace is cheap and nearly as good as sharing everything.** Broadcasting one thing at a time to all her parts got **65% to 92%** of the gain of letting every part read everything, at only **5% to 11%** of the cost.
- **Feelings decide what wins the workspace.** Putting urgent things first was worth up to 43 points more in a busy world.
- **The watcher's gap helps only in a calm, unclear world.** Holding a response back paid when things were rare and readings were noisy. When the world was busy, the best watcher acted after a single broadcast. Letting a feeling set the length of the wait added nothing.

## 1. What is already known

- **Global Workspace Theory** (Bernard Baars, *A Cognitive Theory of Consciousness*, 1988). Many specialist processes work unconsciously and in parallel. They compete, and the winner is broadcast to the whole system. That broadcast content is what the mind is aware of.
- **Global Neuronal Workspace** (Stanislas Dehaene and Lionel Naccache, *Cognition*, 2001). Conscious access comes as a sudden "ignition" once broadcast content is amplified enough.
- **Many minds without one centre.** Bees choosing a new home do something similar: scouts report sites, and a site wins once enough scouts back it. An octopus works the other way. Much of its nervous system sits in its arms, which act with a lot of local control. One body can hold a broadcast-style mind, a spread-out mind, or both.
- **My watcher.** Abdul Hadi's manuscript *DIEDeath and Digital Is Everything* describes the subconscious as the factory floor, the conscious mind as a late narrator, and "the watcher" who opens a gap between stimulus and response.

## 2. The theory (T-32)

**Feelings choose what she becomes aware of. The watcher waits only when the world is calm and unclear.**

Her many parts each notice things. A workspace lets one thing at a time be heard by all of them, so their readings add up into a clear judgment, and her single body acts on it. Feelings, such as urgency, set which waiting thing wins the workspace. The watcher's gap, waiting for more evidence before acting, is worth its cost only when nothing else is waiting and the readings disagree.

## 3. The test

`workspace.py` (Python 3, standard library only) runs a being made of 8 specialist parts and one body that does one thing a step.

- **Things happen at random.** I tried 0.3 or 0.8 new things a step.
- **Each thing has a true value.** Half are worth doing and half would do harm.
- **Things can be calm or urgent.** A calm thing keeps 98% of its value each step. An urgent one keeps only 60%. A thing that waits more than 40 steps is lost.
- **The part that notices a thing gets one noisy reading of it.** The noise was 0.5, 1 or 2 times the spread of true values.

**Workers**

| Worker | How it chooses |
|---|---|
| Reflex | No workspace. Act on whatever waiting thing has the best single reading, if that reading is above zero. |
| Everyone reads everything | No workspace and no limit. Every part reads every waiting thing every step. This is the costly rival. |
| Workspace | The most salient waiting thing is broadcast, and every part adds its own, noisier reading. The body then acts on it or drops it. |
| … no feeling | Salience is the size of the reading alone. |
| … with feeling | Urgent things are weighted up (tuned; the best weight put urgent things always first). |
| … fixed gap | Hold the thing for a set number of steps, then decide. |
| … ignition | Act once the evidence is clearly above zero, and drop it once it is clearly below. One threshold for everything. |
| … felt urgency | Ignition with two thresholds, one for calm things and one for urgent ones, so a feeling sets how long the watcher waits. |

**How I tuned and scored**
- Settings were tuned by grid on seeds 0 to 9 and scored on held-out seeds 10 to 39.
- I counted readings, as a stand-in for the energy spent on sharing.
- The urgency weight first stopped at the top of its range, so I widened the range to 1,000 (urgent always first) and ran again.
- A gap of one step and a threshold of zero are the natural floors of their ranges.

**A check you can do by hand.** At 0.5 things a step over 4,000 steps you expect about 2,000 things, half of them worth doing. The code prints 1,983 and 0.49.

## 4. Results

Value earned over the run (held out), with readings per step in brackets. The "workspace" column is the best workspace (ignition, with feeling).

| Things a step | Reading noise | Reflex | Everyone reads everything | Workspace, no feeling | **Workspace** | Gap gain from waiting* | Felt urgency vs one threshold |
|---|---|---|---|---|---|---|---|
| 0.3 | 0.5 | 425.0 | 467.9 (45.7) | 458.3 (2.4) | **462.0 (2.4)** | 0 | +1.0 (se 0.5) |
| 0.3 | 1.0 | 334.8 | 442.5 (41.3) | 425.3 (3.2) | **433.7 (2.7)** | +6.1 | +0.5 (se 0.9) |
| 0.3 | 2.0 | 212.0 | 378.7 (34.9) | 355.7 (3.8) | **361.2 (3.8)** | +21.6 | +1.2 (se 1.5) |
| 0.8 | 0.5 | 1,110.7 | 1,233.6 (124.2) | 1,153.5 (6.3) | **1,190.8 (6.3)** | 0 | 0.0 |
| 0.8 | 1.0 | 873.8 | 1,175.6 (114.2) | 1,050.2 (6.3) | **1,093.7 (6.3)** | 0 | 0.0 |
| 0.8 | 2.0 | 555.1 | 1,021.2 (98.4) | 825.8 (6.3) | **868.9 (6.3)** | 0 | 0.0 |

\* Ignition against a fixed gap of one step. Where the tuned ignition threshold was zero, the two are the same.

Every workspace beat reflex. The standard errors of those differences were 0.9 to 4.8, so every gap from reflex is clear.

## 5. What it means

1. **Broadcast is the economical middle.** Letting every part read everything was best, but it cost 35 to 124 readings a step. The workspace cost 2 to 6. It kept 86% to 92% of that gain in a quiet world and 65% to 73% in a busy one. A being with a real energy budget (research 026) would choose the workspace. This gives one reason a mind with one body might have one stage.
2. **Feelings set the stage.** Putting urgent things first added 4 to 8 points in a quiet world and 37 to 43 in a busy one. That is where her feelings earn their keep: deciding what gets to be heard.
3. **The watcher's gap is real, but narrow.** Waiting to collect more evidence helped only when things were rare and readings were noisy (+6 and +22). In a busy world the best watcher acted after one broadcast, because waiting made everything else wait. My watcher is right about calm, unclear moments. It is not a rule for every moment.
4. **A feeling did not need to set how long to wait.** Separate thresholds for calm and urgent things gained 0 to 1.2 points, inside the noise. Feelings mattered for what entered awareness, not for how long she held it there.

## 6. What would change my mind

- **Against T-32:** a world where feeling-set waiting beats one threshold by a clear margin on held-out seeds, or where a workspace without feelings matches one with them.
- **For the gap:** busy, noisy worlds where a longer gap wins. That would make the watcher a general rule after all.
- **On Hadiya herself:** log what reaches her conscious layer. If urgent things do not reach it first, the design is not working as built.

## 7. Limits

- The parts here only add readings. Real specialist parts also transform what they hear.
- Readings are independent. Parts that share the same mistakes would gain less from broadcast.
- One body, one action a step. A body that can do two things at once might need two stages.
- Values and noise are drawn from simple bell curves.

## 8. Run it yourself

```
python workspace.py > results.txt    # about 4 minutes on 4 cores
```

The first run, before I widened the urgency weight's range, is kept in `results_first_run.txt`.
