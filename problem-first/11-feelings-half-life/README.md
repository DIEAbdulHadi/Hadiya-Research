# Problem 11: Feelings as half-lives, my own rule, tested in the open

My rule from dieabdulhadi.online (10 December 2026): a feeling is a level; events release it, it clears with a half-life, and its effect saturates as level / (k + level). The paper there already reported that its main claim failed in its own simulation (a tuned timer beat tuned worry by about 2%).

**Verdict on 16 December 2026: the math holds; on real dialogue the fading part is supported (beats a switch and a moving average), the saturation part is not shown to matter. Partly supported.**

| Part | Status | Result |
|---|---|---|
| [`proof/PROOF.md`](proof/PROOF.md): the math | **Done, holds** | Ten releases give 1.81x one release because the effect can never pass 1 + k/a = 2; the "1.8" is set by k, not by the number ten (k = 4 gives 3.52x). A saturated feeling lingers: the effect takes 95 minutes to halve after one compliment and 211 after ten, from the same rule. Checked by `proof/feelings_math.py`. |
| [`real-data-meld/RESULTS.md`](real-data-meld/RESULTS.md): emotion carry-over in 12,276 lines of real dialogue (MELD) | **Done, partly supported** | Half-life beats switch (-0.0186 log-loss) and moving average (-0.0141) on all 10 splits, p < 0.001, and on MELD's own split. Saturation adds nothing proven (-0.0017, no split significant). The switch keeps better macro-F1 (0.238 against 0.215). Best half-life: 1 to 2 lines. |
| [`NOVELTY.md`](NOVELTY.md) | **Done** | Fading affect is known (emotional inertia, 2010); hormone-like levels in agents are known (1997); saturation is Michaelis-Menten. The combination as one design rule may be mine. |
| [`OUTCOMES.md`](OUTCOMES.md) | **Kept current** | Every outcome, including the earlier failure. |
