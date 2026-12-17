"""007c: the tuning check (rule added after research 025). many_troubles.py tuned
each worker one setting at a time. Here the two main rivals, timers by kind and
worries by kind, are each given the same 600 random joint settings drawn from
wider ranges (plus the first tuning's best), on training seeds 0-9. The best is
scored on held-out seeds 10-39, and in the changed world where bad stretches
last 4 times as long.
Python 3, standard library only:  python tuning_check.py > results_tuning_check.txt  (a few minutes)
"""
import random
import many_troubles as m

R = random.Random(7)
NS = [1, 2, 5, 10, 20, 40, 80, 160, 320, 640]
HLS = [1, 2, 5, 10, 20, 40, 80, 160, 320, 640]
KS = [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1]
BASES = [0.0, 0.02, 0.05, 0.1, 0.2, 0.3]


def sample(policy):
    if policy == "timers by kind":
        return {"n_A": R.choice(NS), "n_B": R.choice(NS), "n_C": R.choice(NS), "base": R.choice(BASES)}
    return {"hl_A": R.choice(HLS), "hl_B": R.choice(HLS), "hl_C": R.choice(HLS), "k": R.choice(KS), "base": R.choice(BASES)}


def main():
    print("007c: joint random search (600 settings each, wider ranges) against the first tuning")
    stretched = {s: m.world(s, 4.0) for s in m.TEST}
    res = {}
    for policy in ("timers by kind", "worries by kind"):
        first, _ = m.tune(policy)
        best = (m.mean(policy, first, m.TRAIN), first)
        for _ in range(600):
            p = sample(policy)
            c = m.mean(policy, p, m.TRAIN)
            if c < best[0]:
                best = (c, p)
        for label, prm in (("first tuning", first), ("joint search", best[1])):
            held = [m.run(policy, prm, s) for s in m.TEST]
            x4 = [m.run(policy, prm, s, stretched[s]) for s in m.TEST]
            res[(policy, label)] = (held, x4)
            print(f"{policy:<16} {label:<13} held-out {sum(held) / 30:7.0f}   stretches x4 {sum(x4) / 30:7.0f}   {prm}", flush=True)
    for label in ("first tuning", "joint search"):
        for i, world in ((0, "held-out"), (1, "stretches x4")):
            d = [a - b for a, b in zip(res[("worries by kind", label)][i], res[("timers by kind", label)][i])]
            mu = sum(d) / len(d)
            se = (sum((v - mu) ** 2 for v in d) / (len(d) - 1)) ** 0.5 / len(d) ** 0.5
            print(f"worries minus timers, {label}, {world}: {mu:+.0f} (se {se:.0f})")


if __name__ == "__main__":
    main()
