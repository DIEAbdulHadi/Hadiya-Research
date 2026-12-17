"""014b: links that fade.

In 014 sources of trouble were born but never died, so links between
contexts never went stale. Here sources also die: chance 0.0002 a minute
(world C, about 5,000 minutes of life) or 0.001 (world D, about 1,000). A link learned from a dead source
now points the worker at contexts that are no longer in trouble together.

Workers (timers only: timers beat fading levels in 014):
  designed timers         one timer per starting source + one for the rest
  timers by context       one timer per context, no links
  forming timers          014's learned links, kept forever
  forming, fading links   the same, but every link halves every L minutes
                          (L is tuned like everything else)
Everything else as in 014 (30 contexts, 3 contexts per source, stretches about
500 minutes long, 50% wrong inside, check costs 1, a missed mistake 20).
Tuned on seeds 0-9 by coordinate search (three passes), scored on seeds 10-39.
Python 3, standard library only:  python fading.py > results_fading.txt
"""
import math
import random

C, MINUTES, CHECK, MISS, BASE_ERR = 30, 20000, 1, 20, 0.01
START, END, INSIDE, BIRTH = 0.0005, 0.002, 0.50, 0.0004


def world(seed, death):
    rnd = random.Random(seed)
    sources = [[rnd.sample(range(C), 3), False] for _ in range(3)]
    first = [set(s[0]) for s in sources]
    tasks = []
    for _ in range(MINUTES):
        if rnd.random() < BIRTH:
            sources.append([rnd.sample(range(C), 3), False])
        if death:
            sources = [s for s in sources if rnd.random() >= death]
        for s in sources:
            if rnd.random() < (END if s[1] else START):
                s[1] = not s[1]
        c = rnd.randrange(C)
        err = BASE_ERR
        for ctx, bad in sources:
            if bad and c in ctx:
                err = 1 - (1 - err) * (1 - INSIDE)
        tasks.append((c, rnd.random() < err))
    return first, tasks


CACHE = {}


def get(seed, death):
    if (seed, death) not in CACHE:
        CACHE[(seed, death)] = world(seed, death)
    return CACHE[(seed, death)]


def run(policy, p, seed, death):
    first, tasks = get(seed, death)
    rnd = random.Random(seed + 4242)
    base, n = p.get("base", 0.0), p.get("n", 10)
    T, a, L = p.get("T", 200), p.get("a", 0.5), p.get("L", 0)
    obj = [len(first)] * C
    for i, ctx in enumerate(first):
        for c in ctx:
            obj[c] = i
    left = [0] * C
    W = [[0.0] * C for _ in range(C)]
    last_fade = 0
    recent = []
    cost = 0
    for t, (c, wrong) in enumerate(tasks):
        o = obj[c] if policy == "designed timers" else c
        check = left[o] > 0 or rnd.random() < base
        if left[o] > 0:
            left[o] -= 1
        if not check:
            if wrong:
                cost += MISS
            continue
        cost += CHECK
        if not wrong:
            continue
        if policy in ("designed timers", "timers by context"):
            left[o] = n
            continue
        if L:                                     # fade every link by the time passed
            f = 0.5 ** ((t - last_fade) / L)
            for row in W:
                for d in range(C):
                    row[d] *= f
            last_fade = t
        recent = [(tt, d) for tt, d in recent if t - tt <= T]
        for _, d in recent:
            if d != c:
                W[c][d] += 1
                W[d][c] += 1
        recent.append((t, c))
        row = W[c]
        top = max(row) or 1
        left[c] = n
        for d in range(C):
            if row[d] > 0 and row[d] >= a * top:
                left[d] = max(left[d], n)
    return cost


GRIDS = {
    "designed timers": {"n": [5, 10, 20, 40, 80, 160, 320], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3]},
    "timers by context": {"n": [1, 2, 5, 10, 20, 40, 80, 160], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3]},
    "forming timers": {"n": [1, 2, 5, 10, 20, 40, 80, 160], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3],
                       "T": [10, 25, 50, 200, 800], "a": [0.06, 0.125, 0.25, 0.5, 1]},
    "forming, fading links": {"n": [1, 2, 5, 10, 20, 40, 80, 160], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3],
                              "T": [10, 25, 50, 200, 800], "a": [0.06, 0.125, 0.25, 0.5, 1],
                              "L": [250, 500, 1000, 2000, 4000, 8000, 16000, 32000]},
}


def score(policy, p, seeds, death):
    return sum(run(policy, p, s, death) for s in seeds) / len(seeds)


def tune(policy, death):
    grid = GRIDS[policy]
    p = {k: v[len(v) // 2] for k, v in grid.items()}
    best = score(policy, p, range(10), death)
    for _ in range(3):
        for k, vals in grid.items():
            for v in vals:
                q = dict(p, **{k: v})
                c = score(policy, q, range(10), death)
                if c < best:
                    best, p = c, q
    return p


def table(death, label):
    print(f"\n{label}")
    print(f"{'worker':<24}{'mean cost':>11}{'vs fading links':>18}   settings")
    held = range(10, 40)
    res = {}
    for policy in GRIDS:
        p = tune(policy, death)
        res[policy] = ([run(policy, p, s, death) for s in held], p)
    ref = res["forming, fading links"][0]
    for policy, (costs, p) in res.items():
        d = [x - y for x, y in zip(costs, ref)]
        mu = sum(d) / len(d)
        se = math.sqrt(sum((x - mu) ** 2 for x in d) / (len(d) - 1) / len(d))
        gap = "" if policy == "forming, fading links" else f"{mu:+.0f} (se {se:.0f})"
        print(f"{policy:<24}{sum(costs) / len(costs):>11.0f}{gap:>18}   {p}")


def main():
    print("014b: links that fade (cost = 1 per check + 20 per missed mistake; tuned on seeds 0-9, scored on 10-39)")
    table(0.0002, "world C: sources are born and die (about 5,000 minutes of life)")
    table(0.001, "world D: sources live only about 1,000 minutes (two bad stretches at most)")
    table(0.0, "world A again: sources are born and never die")


if __name__ == "__main__":
    main()
