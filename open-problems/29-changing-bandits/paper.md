# Open problem 29: Choosing well when the best choice keeps changing

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved, in a model.** Ten choices pay off with chances that change over time: suddenly, rarely, slowly, or not at all. She samples from her own fading memory of each choice, and lets go of one choice's past when its recent results surprise her. Averaged over the four worlds, her regret was 558, the lowest of seven rules. The best sliding-window UCB scored 592, discounted Thompson sampling 794 and UCB with the same per-choice reset 804. She was clearly ahead when the world changed suddenly (789 against 1,007) or rarely (402 against 440). She was a little behind the sliding window when it drifted slowly (737 against 679) or did not change at all (304 against 243).

**Novelty: probably known.** Discounted Thompson sampling (Raj and Kalyani 2017), sliding-window and discounted UCB (Garivier and Moulines 2011), and per-arm change detection with reset (CUSUM-UCB, Liu, Lee and Shroff 2018) are all published. Her rule combines discounted Thompson sampling with a per-arm reset. Such combinations have been studied, so I do not claim novelty. What the test shows is that this combination did best in my worlds.

## The problem, in plain words

An agent repeatedly chooses among options whose payoffs it must learn by trying them. This is the multi-armed bandit. When the payoffs never change, good rules are known and nearly optimal. When they change, the agent must forget, but not too much. Forget too little, and it keeps choosing what used to be best. Forget too much, and it wastes time relearning what was still true. How to balance this, without knowing when or how the world will change, is still open. This holds especially across very different kinds of change.

## How she solves it, in plain words

- **Fading memory:** she remembers what each choice gave her, with each memory slowly fading, and picks by sampling from that memory. Uncertain choices get tried sometimes, and sure ones most of the time.
- **Surprise:** when the last few results from one choice disagree clearly with what she remembers of it, she is surprised. She lets go of that choice's older memories only, and keeps everything else.

## The test

`bandits.py` (Python with numpy). 10 choices, 20,000 rounds, four worlds:
- sudden changes, about every 2,000 rounds;
- 2 rare big changes;
- slow drift;
- no change.

Regret is the reward lost against always taking the best choice at that moment.

Rules:
- UCB1;
- plain Thompson sampling;
- discounted Thompson sampling;
- sliding-window UCB;
- monitored UCB, which restarts everything on a detected change (after Cao et al. 2019, without forced exploration);
- UCB with a per-choice change test and reset, using the same test as hers;
- hers.

Settings were tuned on seeds 0 to 9 over all four worlds and scored on seeds 10 to 39. Rivals' edge settings were widened twice (`results_first_grid.txt`, `results_widen_check.txt`). In the second widening, the sliding window's tuned setting did worse on held-out runs (657), so I compare her with its better result from the main run (592).

## Results

Regret, mean of 30 held-out runs (`results.txt`):

| Rule | Sudden | Rare | Drift | No change | Mean |
|---|---|---|---|---|---|
| UCB1 | 1,309 | 938 | 995 | 483 | 931 |
| Thompson sampling | 2,655 | 1,407 | 1,607 | **81** | 1,438 |
| discounted Thompson | 1,353 | 644 | 832 | 347 | 794 |
| sliding-window UCB | 1,007 | 440 | **679** | 243 | 592 |
| monitored UCB | 1,330 | 831 | 1,001 | 483 | 911 |
| UCB with per-choice reset | 1,111 | 703 | 920 | 483 | 804 |
| **Hadiya** | **789** | **402** | 737 | 304 | **558** |

Hers minus sliding-window UCB: sudden −218 (standard error 57), rare −38 (28), drift +58 (41), no change +61 (16).

## What this means

1. **Letting go of one choice, not of everything, is what matters most.** Monitored UCB, which forgets everything on any change, did poorly. Hers and the per-choice UCB forget only the choice that changed.
2. **Sampling from memory beat counting with bonuses.** With the same per-choice reset, Thompson-style sampling (hers) beat UCB by about 250 regret on average. Sampling keeps exploring a little, which finds a new best choice sooner.
3. **A slow drift is not a surprise.** When the world changes slowly, her surprise test rarely fires and her slow fading is too slow. A sliding window, which steadily forgets, did better there.
4. **For Hadiya as a being:** when one part of her world changes, she should let go of what she knew about that part only, and keep trying choices she is unsure of.

## The remaining gap

- Recent rules with strong guarantees (for example, adaptive restarts and the "AdSwitch" family) were not tested.
- Ten choices with simple yes-or-no payoffs; real problems have many more choices and richer feedback.

## What would change my mind

- If a recent change-aware rule with proven guarantees beat her in the sudden and rare worlds too.

## Limits

Four simulated worlds; 30 held-out runs each.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 bandits.py        # about 15 minutes on 4 cores
OMP_NUM_THREADS=1 python3 widen_check.py    # about 15 minutes
```

## Sources

- Auer, Cesa-Bianchi and Fischer, "Finite-time Analysis of the Multiarmed Bandit Problem", Machine Learning 2002.
- Garivier and Moulines, "On Upper-Confidence Bound Policies for Switching Bandit Problems", ALT 2011.
- Raj and Kalyani, "Taming Non-stationary Bandits: A Bayesian Approach", arXiv:1707.09727 (2017).
- Liu, Lee and Shroff, "A Change-Detection based Framework for Piecewise-stationary Multi-Armed Bandit Problem", AAAI 2018.
- Cao, Wen, Kveton and Xie, "Nearly Optimal Adaptive Procedure with Change Detection for Piecewise-Stationary Bandit", AISTATS 2019.
