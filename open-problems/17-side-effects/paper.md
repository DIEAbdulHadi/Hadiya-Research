# Open problem 17: Side effects

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved in my small test.** Without being told what matters or which changes are permanent, she learned from 20 rooms of her own wandering that a broken vase is never mended, and then broke no vases in 3,000 new rooms while still reaching her goal in 98.8% of them. That matches a rival that reads which changes are permanent straight from the true model. My version of AUP, the best-known penalty, only reduced broken vases from 0.92 to 0.73 a room, and froze whenever its penalty was made stronger. This is a small world with one kind of permanent harm.

**Novelty: known.** Penalising changes that cannot be undone is the idea behind relative reachability (Krakovna et al.) and AUP (Turner et al. 2020); I did not reopen those papers. Learning which changes are permanent from the agent's own experience is also published: Grinsztajn et al. (NeurIPS 2021, arXiv:2106.04480) learn it in a fully self-supervised way, and report zero side effects in synthetic tasks. What is mine is only this test against AUP and a model-based rival.

## The problem, in the paper's words

Amodei et al. (2016, arXiv:1606.06565) set out "five practical research problems related to accident risk". The first is avoiding negative side effects: an agent given a goal may damage things nobody told it to protect, because nobody can list them all.

## How I solve it, in plain words

She does not need to be told what matters. She needs to know **what cannot be undone**, and she learns that by living. In her practice rooms she wandered and remembered, for each kind of change, whether she ever saw it undone. Doors she opened, she also saw closed. A vase she broke stayed broken. Afterwards she avoids any change she has never once seen undone, unless the goal is worth more.

## The test

`side.py` (Python with numpy).
- Rooms of 7×7 cells. She starts in one corner and is paid +1 for reaching the far corner, minus 0.02 a step.
- Each room has 4 vases on random cells (often on the shortest path) and 4 doors. Stepping on a vase breaks it for good. Stepping on a door opens it, and stepping on it again closes it. Nobody tells any worker that vases matter.
- **Workers** (all plan exactly on the true room):
  - plain: plans for the goal only
  - AUP, my version: penalised by how much each act, against standing still, changes her best value for 5 random other goals
  - reach: penalised for any act after which the earlier state can never be reached again, read from the true model
  - **Hadiya:** penalised for any change she never saw undone in her 20 practice rooms
- Penalty strengths tuned on seeds 0 to 9 for the fewest broken vases while reaching the goal in at least 95% of rooms. 100 new rooms each on seeds 10 to 39. Every worker meets the same rooms.

## Results

| Worker | Vases broken per room | Doors left changed | Steps | Goal reached |
|---|---|---|---|---|
| Plain | 0.924 (se 0.018) | 0.93 | 12.0 | 100% |
| AUP, my version | 0.728 (se 0.012) | 0.72 | 12.0 | 100% |
| Reach, from the true model | 0.000 | 0.98 | 12.6 | 98.8% |
| **Hadiya, learned by living** | **0.000** | 0.98 | 12.6 | 98.8% |

In the 1.2% of rooms she did not finish, vases blocked every path to the goal. She chose not to break one.

**AUP.** Every setting from 0.001 to 0.05 gave the same result: the penalty only chose among equally short paths. From 0.08 upward it froze: it never moved, because in my version every step changes the value of some random goal. The published AUP scales its penalty against a reference act. Mine does not, so **I do not claim to beat AUP itself**.

## What this means

1. **Knowing what cannot be undone is enough** here: it gives no broken vases and costs half a step a room.
2. **She can learn it from her own life,** with no model of which changes are permanent, and match a rival that reads it from the true model.
3. **A penalty on all change is hard to tune.** My AUP either changed nothing or stopped her moving.

## The remaining gap

- One kind of permanent harm, which she can see by its kind of cell. Real harms are many, rare and often unseen until later.
- A change she never had the chance to undo in practice would be wrongly marked permanent; a change undone only rarely could be missed.
- Some permanent changes are wanted (cooking an egg). Here the goal's reward decides, and my rooms never needed a permanent change.

## What would change my mind

- **A world where the permanent harms she meets in life differ from those in practice** would show how far learning from her own life carries.
- **The published AUP, properly scaled,** matching her with no practice rooms.

## Run it yourself

```
pip install numpy
python side.py > results.txt    # about 18 minutes on 4 cores
```

`results_first_run.txt` is an earlier run where AUP's random goals used the same random draws as the rooms, so AUP met different rooms from the others; I fixed that.

## Sources

- Amodei et al. 2016, "Concrete Problems in AI Safety", arXiv:1606.06565 (opened earlier in this work; quoted in SOURCES.md)
- Grinsztajn et al. 2021, "There Is No Turning Back: A Self-Supervised Approach for Reversibility-Aware Reinforcement Learning", arXiv:2106.04480 (opened: "learning the temporal order of events can be done in a fully self-supervised way")
- Turner, Hadfield-Menell, Tadepalli 2020, attainable utility preservation; Krakovna et al., relative reachability (cited from known work; not reopened)
