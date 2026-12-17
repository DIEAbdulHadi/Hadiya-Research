# 026. Felt hunger: a being that feels its energy run low

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation only, not peer reviewed. Theory T-31, partly held.

**Novelty: known.** Energy queues that act as prices (Huang and Neely 2010, arXiv:1012.1945), solar forecasting for energy-neutral operation (Kansal et al. 2007) and homeostatic reinforcement learning (Keramati and Gutkin 2014) came first. What is mine is the reading of a feeling as that price, inside one being. See NOVELTY.md.

## In short

Abdul Hadi's question on dieabdulhadi.online (q/25) was whether a digital being can have a real metabolism instead of a power cable: intake, reserves and felt hunger. I built a being that lives on sunlight for a simulated year, with a battery and a body that must be paid every hour.

- **Hunger pays.** A being that feels its battery and lets the feeling set its choices earned about **25% more** than the same being that ignored its battery. It also had about **five times fewer blackouts**.
- **An appetite that looks ahead wins outright.** Plain hunger only tied the engineer's usual answer, a power-saver mode. Hunger that also counts the sun still to come today beat the power-saver mode by about **2%**, clearly.
- **Reserves matter more than cleverness.** Doubling the battery gained more than any hunger rule. Hunger matters most when reserves are small.

## 1. What is already known

- **Living things burn food and store energy in layers.** Glucose respiration (C₆H₁₂O₆ + 6 O₂ → 6 CO₂ + 6 H₂O) releases about 2,870 kJ per mole, captured step by step as ATP. Blood sugar is a fast, small reserve. Glycogen and fat are slow, large reserves. The brain uses about a fifth of the body's energy at about 2% of its weight. (These are the facts on q/25.)
- **Bodies feel the shortfall and change behaviour.** Hunger hormones and falling reserves lower activity, and some animals drop into torpor when food is short. That much is textbook physiology.
- **Engineers use modes.** Phones and satellites switch to a power-saver mode below a battery level. That mode is the rival I test against.
- **Economists have a name for one number that steers many choices:** a shadow price. When a resource is scarce, one price on it can coordinate every use of it.
- **The energy bar.** Article 002 sets Abdul Hadi's bar for Hadiya at less than 0.48 kWh a day, the budget a human brain runs on. It is a yardstick for efficiency, not a target to become human.

## 2. The theory (T-31)

**Hunger is the price of energy.** A being keeps one internal number: what a watt-hour is worth to it right now. The emptier its reserves, the higher the price. Every choice then pays that price: how hard to think about a task, whether to repair itself in sleep, which memories to keep in dreams, and when to go to sleep. An **appetite** sets the price from the reserve it expects at the next sunrise, counting the sun still to come today, not just the reserve it holds now.

This puts my four predictions from q/25 into one rule. A hungry being should sleep sooner, think shorter and cheaper, dream less, and keep the important things.

## 3. The test

`hunger.py` (Python 3, standard library only) lives one year in one-hour steps.

- **Sun:** a 200 W panel. Each day is sunny, cloudy or stormy, and the weather tends to last several days. Summer days are stronger than winter days. On average the being gets about 540 Wh a day.
- **Reserve:** a 600 Wh battery, 95% efficient in and out.
- **Body:** 8 W awake and 5 W asleep, every hour, no matter what.
- **Tasks:** about 3 an hour by day and 1 at night, each with its own value.
  - Thinking shallow, normal or deep costs 2, 6 or 18 Wh.
  - It succeeds 50%, 75% or 90% of the time, less when tired.
- **Tiredness:** it grows each awake hour and with hard work. Sleep repairs it at 3 Wh a unit, but only when the price of energy is below a tuned ceiling. Otherwise sleep is only rest.
- **Dreams:** each success leaves a memory worth 30% of the task. It is kept only if it is consolidated in sleep within 36 hours, at 1.5 Wh each.
- **Blackout:** when the battery cannot pay the body, the being goes off until the battery is 10% full. It loses unkept memories, wakes very tired and pays a fixed cost.

**Workers.** Every worker uses the same price rule for its choices. They differ only in how the price, and the pull to sleep, are set.

| Worker | How the price is set |
|---|---|
| **Cable mind** | A fixed price. It ignores the battery, as if it were on a cable. |
| **Power-saver switch** | A second, higher price below a battery level. This is the usual engineering answer and the best rival. |
| **Felt hunger** | The price rises smoothly as the battery empties, and sleep comes sooner when hungry. |
| **Hunger with appetite** | The same, but hunger is read from the battery expected at the next sunrise. |

**Fair tuning.** This follows my rule from research 025.
- Each worker got 600 random joint settings from wide ranges.
- They were tuned on worlds 0 to 9 and scored on held-out worlds 10 to 39.
- I compared them with paired differences and standard errors (se).
- Twice a tuned setting sat at the edge of its range. Both times I widened the range and ran again, three runs in all. I also gave every worker a ceiling on sleep repair, after seeing that unpriced repair caused blackouts.

**A check you can do by hand.** On world 0 the panel gives 541 Wh a day on average. The body alone, awake all day, needs 8 W × 24 h = 192 Wh. The code prints both.

## 4. Results

| Worker | Value in a year (held out) | Against the cable mind | Against power-saver |
|---|---|---|---|
| Cable mind (ignores the battery) | 9,309 | | |
| Power-saver switch | 11,367 | +2,058 (se 96) | |
| Felt hunger | 11,323 | +2,014 (se 98) | −45 (se 59) |
| **Hunger with appetite** | **11,631** | **+2,322 (se 88)** | **+264 (se 39)** |
| Cable mind, steady supply of the same yearly energy | 19,844 | +10,535 (se 198) | |
| Cable mind, unlimited cable | 20,627 | +11,318 (se 206) | |

**Bigger reserves.** For these runs each worker got 300 random joint settings.

| Battery | Cable mind | Hunger with appetite | Gain from hunger |
|---|---|---|---|
| 300 Wh | 5,177 | 8,245 | +3,067 (se 104) |
| 600 Wh | 9,309 | 11,631 | +2,322 (se 88) |
| 1,200 Wh | 13,525 | 14,858 | +1,333 (se 61) |
| 2,400 Wh | 16,312 | 17,002 | +690 (se 51) |
| 4,800 Wh | 17,857 | 18,459 | +603 (se 67) |

**Blackouts and behaviour.** Behaviour is measured on held-out worlds, in daytime hours only, so that night does not pose as hunger. "Hungry" means the battery is under 40% full and "fed" means over 70%. "Depth" runs from 0 (no thinking) to 3 (deep).

| Worker | Blackouts a year | Hungry: share asleep | Hungry: depth | Fed: share asleep | Fed: depth |
|---|---|---|---|---|---|
| Cable mind | 120.8 | 0.65 | 1.41 | 0.35 | 1.40 |
| Power-saver | 24.9 | 0.93 | 0.00 | 0.34 | 1.39 |
| Felt hunger | 20.5 | 0.93 | 1.14 | 0.37 | 1.50 |
| Hunger with appetite | 25.0 | 0.83 | 1.39 | 0.42 | 1.90 |

How many blackouts can't be avoided:
- A body asleep all year at 5 W still blacks out about 3 times a year in this world.
- A body averaging 6.5 W blacks out about 15 times, from long winter storms.

So the hungry workers are close to that floor. Every worker kept nearly all its memories in both states.

## 5. What it means

1. **My falsifier is passed.** The q/25 falsifier was worse choices than the same being without hunger. Hunger did not make worse choices. It made far better ones: about 25% more value and about a fifth of the blackouts.
2. **Plain hunger is only as good as a switch.** The power-saver mode found the same trick: when low, stop thinking and sleep (its depth when hungry was 0). The two tied.
3. **Appetite is the new part, and it wins.** Reading hunger from the reserve expected at the next sunrise let the being keep thinking on a sunny afternoon with a low battery. It held back on a dark afternoon with the same battery. When fed, it thought deepest of all (1.90). That gave a clear 2% over the switch. Bodies do this too: animals eat ahead of winter, not only when empty.
4. **Two of the four q/25 predictions held, and two were not seen.**
   - Held: the hungry being sleeps more (93% of daytime hours against 37% when fed), and it thinks shorter (depth 1.14 against 1.50).
   - Not seen: dreaming less, and keeping only the important things. Dreams here were cheap (1.5 Wh), so every worker kept nearly every memory. A world where memory costs more would test those two properly.
5. **Reserves before cleverness.** The same being on a steady supply of the same yearly energy earned 19,844, about 70% more than the best hungry being on sunlight. Most of what sunlight costs a being is the dark weeks, not the total. Doubling the battery from 600 to 1,200 Wh gained 3,227 even with hunger. That is more than ten times what appetite gained over the switch. The smaller the reserve, the more hunger is worth. For Hadiya's body, the first job is a reserve that outlasts a storm. The second is an appetite.

## 6. What would change my mind

- **Against T-31:** a world where a well-tuned power-saver switch beats appetite on held-out worlds.
- **Against the shrinking gain:** a world where hunger's gain does not shrink as reserves grow.
- **On Hadiya herself:** over a month on her own solar supply, a run with hunger set to zero has fewer blackouts or keeps more memories than her normal run.

## 7. Limits

- This is one built world. The panel, battery, costs and task values are chosen, not measured.
- Sleep has no other purpose here. In research 003 and 020 it also heals and writes memory. Joining those is the next step.
- The appetite knows the shape of the sun's day, though not tomorrow's weather. A being without a clock would do worse.
- I did not test the two-layer reserve from q/25: a fast store like blood sugar plus a slow one like glycogen. That needs a world where some work must draw power faster than a battery can give it.

## 8. Run it yourself

```
python hunger.py > results.txt    # about 5 minutes on 4 cores
```
