"""025d: old trouble that returns after a long quiet. Does a slowly fading
feeling pay off then?

Research 025 found no advantage for a power-law fade when trouble came and
went on several timescales. Its section 5 named the case that might change
that: old kinds of trouble that go quiet for a long time and then come back,
in the same places. A feeling with a long tail would still be a little raised
when the trouble returns.

World: research 014's 30 contexts and hidden sources (3 contexts each), but a
source now sleeps and wakes. While awake (about 3,000 minutes on average) it has
its usual bad stretches (about 500 minutes, 50% of its tasks wrong). Then it
goes quiet for about 5,000 minutes and wakes again, in the same contexts.
New sources are still born. 20,000 minutes; check costs 1, a missed mistake 20.

Workers (all with one alert per context and 014's learned links):
  forming timers       check the next n tasks in the context
  half-life feeling    one fading level
  two half-lives       a fast and a slow fading level added together (the slow
                       part has its own share s), the shape of many biological decays
  power-law feeling    (1 + age/t0)^(-nu)
Fair tuning (the rule from 025): each worker gets the same 300 random joint
settings from wide ranges on seeds 0-9; the best is scored on seeds 10-39.
Python 3, standard library only:  python returning.py > results_returning.txt  (about 20 minutes)
"""
import math
import random

C, MINUTES, CHECK, MISS, BASE_ERR = 30, 20000, 1, 20, 0.01
START, END, INSIDE, BIRTH = 0.0005, 0.002, 0.50, 0.0004
SLEEP, WAKE = 1 / 3000, 1 / 5000


def world(seed):
    rnd = random.Random(seed)
    sources = [[rnd.sample(range(C), 3), False, True] for _ in range(3)]   # contexts, bad, awake
    tasks = []
    for _ in range(MINUTES):
        if rnd.random() < BIRTH:
            sources.append([rnd.sample(range(C), 3), False, True])
        for s in sources:
            if s[2] and rnd.random() < SLEEP:
                s[2], s[1] = False, False
            elif not s[2] and rnd.random() < WAKE:
                s[2] = True
            if s[2] and rnd.random() < (END if s[1] else START):
                s[1] = not s[1]
        c = rnd.randrange(C)
        err = BASE_ERR
        for ctx, bad, awake in sources:
            if bad and c in ctx:
                err = 1 - (1 - err) * (1 - INSIDE)
        tasks.append((c, rnd.random() < err))
    return tasks


WORLDS = {s: world(s) for s in range(40)}


def level(policy, p, evs, t):
    if policy == "half-life feeling":
        lam = math.log(2) / p["hl"]
        return sum(w * math.exp(-lam * (t - ti)) for ti, w in evs)
    if policy == "two half-lives":
        l1, l2 = math.log(2) / p["hl"], math.log(2) / p["hl2"]
        return sum(w * ((1 - p["s"]) * math.exp(-l1 * (t - ti)) + p["s"] * math.exp(-l2 * (t - ti))) for ti, w in evs)
    return sum(w * (1 + (t - ti) / p["t0"]) ** (-p["nu"]) for ti, w in evs)


def run(policy, p, seed):
    rnd = random.Random(seed + 4242)
    left = [0] * C
    events = [[] for _ in range(C)]
    W = [[0] * C for _ in range(C)]
    recent, cost = [], 0
    T, a, base = p["T"], p["a"], p["base"]
    for t, (c, wrong) in enumerate(WORLDS[seed]):
        if policy == "forming timers":
            check = left[c] > 0 or rnd.random() < base
            if left[c] > 0:
                left[c] -= 1
        else:
            lv = level(policy, p, events[c], t)
            check = rnd.random() < max(base, lv / (p["k"] + lv))
        if not check:
            cost += MISS if wrong else 0
            continue
        cost += CHECK
        if not wrong:
            continue
        recent = [(tt, d) for tt, d in recent if t - tt <= T]
        for _, d in recent:
            if d != c:
                W[c][d] += 1
                W[d][c] += 1
        recent.append((t, c))
        row = W[c]
        top = max(row) or 1
        for d, w in [(c, 1.0)] + [(d, row[d] / top) for d in range(C) if d != c and row[d] >= a * top]:
            if policy == "forming timers":
                left[d] = max(left[d], p["n"])
            else:
                events[d].append((t, w))
                if len(events[d]) > 40:
                    events[d].pop(0)
    return cost


SPACE = {
    "common": {"T": [10, 25, 50, 200, 800], "a": [0.06, 0.125, 0.25, 0.5, 1], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3]},
    "forming timers": {"n": [1, 2, 5, 10, 20, 40, 80, 160, 320]},
    "half-life feeling": {"hl": [5, 10, 20, 40, 80, 160, 320, 640, 1280, 2560, 5120], "k": [0.002, 0.004, 0.008, 0.015, 0.03, 0.06, 0.125, 0.25, 0.5, 1]},
    "two half-lives": {"hl": [5, 10, 20, 40, 80, 160, 320], "hl2": [640, 1280, 2560, 5120, 10240], "s": [0.01, 0.03, 0.1, 0.3],
                       "k": [0.002, 0.004, 0.008, 0.015, 0.03, 0.06, 0.125, 0.25, 0.5, 1]},
    "power-law feeling": {"t0": [1, 5, 20, 80, 320, 1280], "nu": [0.1, 0.25, 0.5, 1, 2, 4, 8], "k": [0.002, 0.004, 0.008, 0.015, 0.03, 0.06, 0.125, 0.25, 0.5, 1]},
}


def main():
    print("025d: old trouble returns after long quiet (300 random joint settings per worker; tuned on 0-9, scored on 10-39)\n")
    rng = random.Random(25)
    res = {}
    for policy in ("forming timers", "half-life feeling", "two half-lives", "power-law feeling"):
        space = dict(SPACE["common"], **SPACE[policy])
        best = None
        for _ in range(300):
            p = {k: rng.choice(v) for k, v in space.items()}
            c = sum(run(policy, p, s) for s in range(10)) / 10
            if best is None or c < best[0]:
                best = (c, p)
        held = [run(policy, best[1], s) for s in range(10, 40)]
        res[policy] = held
        print(f"{policy:<19} held-out {sum(held) / 30:8.0f}   {best[1]}", flush=True)
    ref = res["forming timers"]
    print()
    for policy in ("half-life feeling", "two half-lives", "power-law feeling"):
        d = [x - y for x, y in zip(res[policy], ref)]
        mu = sum(d) / len(d)
        se = math.sqrt(sum((v - mu) ** 2 for v in d) / (len(d) - 1) / len(d))
        print(f"{policy} minus forming timers: {mu:+.0f} (se {se:.0f})")


if __name__ == "__main__":
    main()
