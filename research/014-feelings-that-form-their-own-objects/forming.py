"""014 (007b): feelings that form their own objects.

007 found that feelings by kind tie with timers by kind, and gave a reason
(T-15): a feeling needs an object. But in 007 the designer was told the kinds
of trouble in advance. A being that grows meets kinds of trouble nobody
designed for. This test asks: can a worker learn the objects of its feelings
from its own mistakes, and does that beat a worker whose objects were fixed
by its designer?

World (one task per minute, 20,000 minutes, held-out seeds):
  every task happens in one of 30 contexts (places, people, kinds of job),
  chosen at random. Trouble comes from hidden sources. Each source touches
  3 random contexts and has its own bad stretches (start 0.0005/min,
  end 0.002/min, so about 500 minutes long; 50% of its tasks wrong inside). The world starts
  with 3 sources; new ones are born at random (0.0004/min, about 8 more over
  the run), each touching 3 new random contexts. Outside a stretch 1% of
  tasks go wrong. A check costs 1 and catches the mistake; a missed one
  costs 20. The worker only learns a task was wrong by checking it.

Workers:
  never / always
  one worry               one feeling for everything (007's "one worry")
  designed timers         the designer knew the 3 starting sources: one timer
                          per source plus one for "everything else"
  designed worries        the same 4 objects, as feelings (half-lives)
  worries by context      one feeling per context, no sharing
  timers by context       one timer per context, no sharing
  forming worries         one feeling per context; two contexts become linked
                          each time mistakes are found in both within T
                          minutes; a found mistake raises its own context's
                          feeling by 1 and each linked context's by a times
                          the link's share of the strongest link
  forming timers          the same learned links, with timers: a found mistake
                          starts a timer of n tasks in its context and in every
                          context linked at least a times the strongest link
Every tuned worker gets the same search: coordinate search over its grid,
three passes, on training seeds 0-9; scored on held-out seeds 10-39.
No tuned setting below ends at the edge of its grid unless marked.
Python 3, standard library only:  python forming.py > results.txt  (a few minutes)
"""
import math
import random

C, MINUTES, CHECK, MISS, BASE_ERR = 30, 20000, 1, 20, 0.01
START, END, INSIDE, BIRTH = 0.0005, 0.002, 0.50, 0.0004


def world(seed, birth=BIRTH):
    rnd = random.Random(seed)
    sources = [[rnd.sample(range(C), 3), False] for _ in range(3)]
    first = [set(s[0]) for s in sources]
    tasks = []
    for _ in range(MINUTES):
        if rnd.random() < birth:
            sources.append([rnd.sample(range(C), 3), False])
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


WORLDS = {}


def get(seed, birth):
    key = (seed, birth)
    if key not in WORLDS:
        WORLDS[key] = world(seed, birth)
    return WORLDS[key]


def run(policy, p, seed, birth=BIRTH):
    first, tasks = get(seed, birth)
    rnd = random.Random(seed + 4242)
    base = p.get("base", 0.0)
    obj_of = [len(first)] * C                         # designed objects: 3 sources + "else"
    for i, ctx in enumerate(first):
        for c in ctx:
            obj_of[c] = i
    n_obj = {"one worry": 1, "designed timers": 4, "designed worries": 4}.get(policy, C)
    lvl = [0.0] * n_obj
    last = [0] * n_obj
    left = [0] * n_obj
    hl = p.get("hl", 20.0)
    lam = math.log(2) / hl
    k = p.get("k", 1.0)
    W = [[0] * C for _ in range(C)]
    recent = []
    T, a, n = p.get("T", 200), p.get("a", 0.5), p.get("n", 20)
    cost = 0
    for t, (c, wrong) in enumerate(tasks):
        o = 0 if policy == "one worry" else (obj_of[c] if policy.startswith("designed") else c)
        if policy == "never":
            check = False
        elif policy == "always":
            check = True
        elif "timers" in policy:
            check = left[o] > 0 or rnd.random() < base
            if left[o] > 0:
                left[o] -= 1
        else:
            level = lvl[o] * math.exp(-lam * (t - last[o]))
            lvl[o], last[o] = level, t
            check = rnd.random() < max(base, level / (k + level))
        if check:
            cost += CHECK
            if wrong:
                if policy.startswith("forming"):
                    recent = [(tt, d) for tt, d in recent if t - tt <= T]
                    for _, d in recent:
                        if d != c:
                            W[c][d] += 1
                            W[d][c] += 1
                    recent.append((t, c))
                    row = W[c]
                    top = max(row) or 1
                    if policy == "forming worries":
                        for d in range(C):
                            if d == c or row[d]:
                                add = 1.0 if d == c else a * row[d] / top
                                lvl[d] = lvl[d] * math.exp(-lam * (t - last[d])) + add
                                last[d] = t
                    else:
                        left[c] = n
                        for d in range(C):
                            if row[d] and row[d] >= a * top:
                                left[d] = max(left[d], n)
                elif "timers" in policy:
                    left[o] = n
                elif policy != "always":
                    lvl[o] += 1.0
        elif wrong:
            cost += MISS
    return cost


GRIDS = {
    "one worry": {"hl": [5, 10, 20, 40, 80, 160, 320, 640], "k": [0.03, 0.06, 0.125, 0.25, 0.5, 1, 2, 4], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3]},
    "designed timers": {"n": [5, 10, 20, 40, 80, 160, 320, 640], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3]},
    "designed worries": {"hl": [5, 10, 20, 40, 80, 160, 320, 640], "k": [0.03, 0.06, 0.125, 0.25, 0.5, 1, 2, 4], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3]},
    "worries by context": {"hl": [40, 80, 160, 320, 640, 1280, 2560, 5120], "k": [0.03, 0.06, 0.125, 0.25, 0.5, 1, 2, 4], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3]},
    "forming worries": {"hl": [40, 80, 160, 320, 640, 1280, 2560, 5120], "k": [0.03, 0.06, 0.125, 0.25, 0.5, 1, 2, 4], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3],
                        "T": [10, 25, 50, 200, 800], "a": [0.06, 0.125, 0.25, 0.5, 1]},
    "timers by context": {"n": [1, 2, 5, 10, 20, 40, 80, 160], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3]},
    "forming timers": {"n": [1, 2, 5, 10, 20, 40, 80, 160], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3], "T": [10, 25, 50, 200, 800], "a": [0.06, 0.125, 0.25, 0.5, 1]},
}


def score(policy, p, seeds, birth):
    return sum(run(policy, p, s, birth) for s in seeds) / len(seeds)


def tune(policy, birth):
    grid = GRIDS[policy]
    p = {key: vals[len(vals) // 2] for key, vals in grid.items()}
    best = score(policy, p, range(10), birth)
    for _ in range(3):
        for key, vals in grid.items():
            for v in vals:
                q = dict(p, **{key: v})
                c = score(policy, q, range(10), birth)
                if c < best:
                    best, p = c, q
    return p


def stderr(xs):
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs))


def table(birth, label):
    print(f"\n{label}")
    print(f"{'worker':<20}{'mean cost':>11}{'vs forming worries':>21}   settings")
    held = range(10, 40)
    results = {}
    for policy in ["never", "always"] + list(GRIDS):
        p = tune(policy, birth) if policy in GRIDS else {}
        results[policy] = ([run(policy, p, s, birth) for s in held], p)
    ref = results["forming worries"][0]
    for policy, (costs, p) in results.items():
        diffs = [x - y for x, y in zip(costs, ref)]
        gap = sum(diffs) / len(diffs)
        gtxt = "" if policy == "forming worries" else f"{gap:+.0f} (se {stderr(diffs):.0f})"
        edge = [key for key, v in p.items() if policy in GRIDS and v in (GRIDS[policy][key][0], GRIDS[policy][key][-1]) and key != "base" and not (key == "a" and v == 1)]
        mark = f"  (at grid edge: {', '.join(edge)})" if edge else ""
        print(f"{policy:<20}{sum(costs) / len(costs):>11.0f}{gtxt:>21}   {p}{mark}")


def main():
    print("014 (007b): feelings that form their own objects")
    print("cost = 1 per check + 20 per missed mistake; tuned on seeds 0-9, scored on 10-39")
    print("'vs forming worries' = mean paired difference (positive = worse than forming worries)")
    table(BIRTH, "world A: new kinds of trouble keep appearing (about 8 new sources)")
    table(0.0, "world B: only the 3 kinds the designer knew (no new sources)")


if __name__ == "__main__":
    main()
