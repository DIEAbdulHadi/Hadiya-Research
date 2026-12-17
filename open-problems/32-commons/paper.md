# Open problem 32: Sharing a resource without ruining it

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 12 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved, in a model; tied with a known rule.** Ten agents harvest a stock that regrows. Six follow a rule; four are either more of the same, always greedy, sometimes greedy, greedy until fines make it unprofitable, or self-interested learners who keep whatever pays best. Her rule pools what the family saw, keeps a fading memory of who took too much, and fines them as a family, more as the evidence grows. It tied Ostrom's graduated sanctions done as a family (mean payoff 0.436 each). Both kept the stock alive every time and beat peer punishment (0.424) and plain restraint (0.422). Copying what others take had the highest mean payoff (0.462), but when everyone copied, the stock collapsed in 63 to 70% of runs. Against agents who can never be deterred, no rule that keeps the stock alive did as well as joining in.

**Novelty: known.** Peer punishment (Fehr and Gächter 2002), pool punishment (Sigmund et al. 2010) and graduated sanctions with community monitoring (Ostrom 1990) are published. Her fading memory added nothing measurable over never-forgiven graduated sanctions. Recent work shows teams of language-model agents often ruin a shared resource (GovSim, Piatti et al. 2024). This test does not include such agents.

## The problem, in plain words

When many agents share one resource, such as a fishery, a network link or an API quota, each gains by taking a little more, and together they can ruin it. Elinor Ostrom showed that real communities avoid this with monitoring, graduated sanctions and clear membership. How self-interested learning agents, including AI agents acting for different owners, can keep a commons alive when they see each other only imperfectly is an open problem for multi-agent systems.

## How she solves it, in plain words

- **The family watches together.** Each follower sees the others' harvests with noise; pooling what all of them saw cancels much of the noise.
- **Memory of who led the family wrong.** Evidence of taking too much builds up and slowly fades, so one noisy look does not condemn anyone, and a reformed agent is forgiven over time.
- **Graduated fines, paid as a family.** The fine grows with the evidence, up to six times the basic fine, and the cost is shared, not paid six times over.

## The test

`commons.py` (Python with numpy).

- **Stock:** logistic regrowth (rate 0.25, capacity 100); a fair share steers the stock to half capacity.
- **Sanctions:** a fine costs 0.05 and takes 0.25; a fair share is about 0.6 a round.
- **Observation noise:** 20% or 60%.
- **Length:** 300 rounds.
- **Tuning:** settings were tuned on seeds 0 to 9 over all kinds of other agents, then scored on seeds 10 to 39.
- **First design:** the first design had no other agents who could be deterred, so fines never paid and every tuned rule switched them off (`results_first_design.txt`). I added the learner to fix that.

## Results

Followers' mean payoff per round, held-out runs (`results.txt`). Collapse rate was 0 for every rule except copying.

| Rule | No defectors | Always greedy | Sometimes greedy | Deterred by fines | Learner | Mean |
|---|---|---|---|---|---|---|
| restraint, no sanctions | 0.614 | 0.298 | 0.513 | 0.298 | 0.385 | 0.422 |
| copy what others take | 0.23 (collapse 63-70%) | **0.492** | **0.568** | **0.492** | 0.522 | **0.462** |
| peer punishment | 0.606 | 0.153 | 0.480 | 0.376 | 0.508 | 0.424 |
| pool punishment | 0.614 | 0.281 | 0.510 | 0.281 | 0.388 | 0.415 |
| Ostrom, graduated, as a family | 0.614 | 0.109 | 0.477 | 0.413 | 0.569 | 0.436 |
| **Hadiya** | 0.614 | 0.102 | 0.474 | 0.418 | **0.572** | 0.436 |

(Each cell averages the two noise levels.)

## What this means

1. **Sanctions pay only against those who can learn from them.** Against learners, her rule and Ostrom's took 0.57 a round, against 0.39 for restraint. Against agents who never change, every fine was wasted.
2. **Copying others is tempting and ruinous.** It earned the most on average, but a community made only of copiers usually destroyed the stock.
3. **Watching together and sanctioning as one is what matters.** Pooled, graduated sanctions beat each agent punishing on its own. Fading memory added nothing over never forgiving in these worlds.
4. **For Hadiya as a being:** when she shares a world with others, her family should watch together, answer greed with fines that grow, and keep its own share fair, even when copying the greedy would pay more today.

## Limits

- No retaliation, no exclusion and no communication; real commons have all three.
- Five kinds of other agents; language-model agents were not tested.
- Peer punishment and Ostrom (individual) tuned to the same setting, so their rows are identical.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 commons.py    # about 8 minutes on 4 cores
```

## Sources

- Hardin, "The Tragedy of the Commons", Science 1968.
- Ostrom, "Governing the Commons", Cambridge University Press 1990.
- Fehr and Gächter, "Altruistic punishment in humans", Nature 2002.
- Sigmund, De Silva, Traulsen and Hauert, "Social learning promotes institutions for governing the commons", Nature 2010.
- Fischbacher, Gächter and Fehr, "Are people conditionally cooperative?", Economics Letters 2001.
- Piatti et al., "Cooperate or Collapse: Emergence of Sustainable Cooperation in a Society of LLM Agents" (GovSim), NeurIPS 2024.
