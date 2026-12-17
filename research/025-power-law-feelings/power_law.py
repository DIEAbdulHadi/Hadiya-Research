"""025: feelings that fade like phase-change matter (a power law) instead of
by a half-life.

Article 024 found that phase-change memory fades as a power of time,
R ~ t^0.1, never settling, the way human forgetting is often described. Can
a feeling carried by such matter beat a half-life feeling, or a plain counter?

The world is research 014's (30 contexts, hidden sources of trouble, each
touching 3 contexts; new sources are born; check costs 1, a missed mistake
20), with two kinds of trouble length:
  one timescale     every bad stretch lasts about 500 minutes (014's world A)
  many timescales   each source's stretches last about 50, 500 or 5,000
                    minutes, chosen at random when the source is born
Workers (all with one alert per context and 014's learned links):
  forming timers         check the next n tasks in the context (014's winner)
  half-life feeling      level fades by a half-life; check chance level/(k+level)
  power-law feeling      each found mistake adds (1 + age/t0)^(-nu) to the level,
                         so it fades fast at first and then ever more slowly
Every worker is tuned by the same coordinate search (three passes) on seeds
0-9 and scored on seeds 10-39.
Python 3, standard library only:  python power_law.py > results.txt  (a few minutes)
"""
import math
import random

C, MINUTES, CHECK, MISS, BASE_ERR = 30, 20000, 1, 20, 0.01
START, INSIDE, BIRTH = 0.0005, 0.50, 0.0004


def world(seed, many):
    rnd = random.Random(seed)

    def new_source():
        end = rnd.choice((0.02, 0.002, 0.0002)) if many else 0.002
        return [rnd.sample(range(C), 3), False, end]
    sources = [new_source() for _ in range(3)]
    tasks = []
    for _ in range(MINUTES):
        if rnd.random() < BIRTH:
            sources.append(new_source())
        for s in sources:
            if rnd.random() < (s[2] if s[1] else START):
                s[1] = not s[1]
        c = rnd.randrange(C)
        err = BASE_ERR
        for ctx, bad, _ in sources:
            if bad and c in ctx:
                err = 1 - (1 - err) * (1 - INSIDE)
        tasks.append((c, rnd.random() < err))
    return tasks


CACHE = {}


def get(seed, many):
    if (seed, many) not in CACHE:
        CACHE[(seed, many)] = world(seed, many)
    return CACHE[(seed, many)]


def run(policy, p, seed, many):
    tasks = get(seed, many)
    rnd = random.Random(seed + 4242)
    base, k, T, a = p.get("base", 0.0), p.get("k", 0.5), p.get("T", 50), p.get("a", 0.25)
    left = [0] * C
    events = [[] for _ in range(C)]          # (time, weight) of found mistakes, per context
    lam = math.log(2) / p.get("hl", 100)
    t0, nu, n = p.get("t0", 20), p.get("nu", 0.5), p.get("n", 10)
    W = [[0] * C for _ in range(C)]
    recent, cost = [], 0
    for t, (c, wrong) in enumerate(tasks):
        if policy == "forming timers":
            check = left[c] > 0 or rnd.random() < base
            if left[c] > 0:
                left[c] -= 1
        else:
            if policy == "half-life feeling":
                lvl = sum(w * math.exp(-lam * (t - ti)) for ti, w in events[c])
            else:
                lvl = sum(w * (1 + (t - ti) / t0) ** (-nu) for ti, w in events[c])
            check = rnd.random() < max(base, lvl / (k + lvl))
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
        targets = [(c, 1.0)] + [(d, row[d] / top) for d in range(C) if d != c and row[d] >= a * top]
        for d, w in targets:
            if policy == "forming timers":
                left[d] = max(left[d], n)
            else:
                events[d].append((t, w))
                if len(events[d]) > 40:
                    events[d].pop(0)
    return cost


GRIDS = {
    "forming timers": {"n": [1, 2, 5, 10, 20, 40, 80, 160], "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3],
                       "T": [10, 25, 50, 200, 800], "a": [0.125, 0.25, 0.5, 1]},
    "half-life feeling": {"hl": [10, 20, 40, 80, 160, 320, 640, 1280, 2560], "k": [0.03, 0.06, 0.125, 0.25, 0.5, 1, 2],
                          "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3], "T": [10, 25, 50, 200, 800], "a": [0.125, 0.25, 0.5, 1]},
    "power-law feeling": {"t0": [1, 5, 20, 80, 320], "nu": [0.1, 0.25, 0.5, 1, 2], "k": [0.03, 0.06, 0.125, 0.25, 0.5, 1, 2],
                          "base": [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3], "T": [10, 25, 50, 200, 800], "a": [0.125, 0.25, 0.5, 1]},
}


def score(policy, p, seeds, many):
    return sum(run(policy, p, s, many) for s in seeds) / len(seeds)


def tune(policy, many):
    grid = GRIDS[policy]
    p = {key: v[len(v) // 2] for key, v in grid.items()}
    best = score(policy, p, range(10), many)
    for _ in range(3):
        for key, vals in grid.items():
            for v in vals:
                q = dict(p, **{key: v})
                cst = score(policy, q, range(10), many)
                if cst < best:
                    best, p = cst, q
    return p


def table(many, label):
    print(f"\n{label}")
    print(f"{'worker':<20}{'mean cost':>11}{'vs power law':>18}   settings")
    res = {}
    for policy in GRIDS:
        p = tune(policy, many)
        res[policy] = ([run(policy, p, s, many) for s in range(10, 40)], p)
    ref = res["power-law feeling"][0]
    for policy, (costs, p) in res.items():
        d = [x - y for x, y in zip(costs, ref)]
        mu = sum(d) / len(d)
        se = math.sqrt(sum((v - mu) ** 2 for v in d) / (len(d) - 1) / len(d))
        gap = "" if policy == "power-law feeling" else f"{mu:+.0f} (se {se:.0f})"
        print(f"{policy:<20}{sum(costs) / len(costs):>11.0f}{gap:>18}   {p}", flush=True)


def main():
    print("025: power-law feelings (cost = 1 per check + 20 per missed mistake; tuned on seeds 0-9, scored on 10-39)")
    table(False, "one timescale (bad stretches about 500 minutes)")
    table(True, "many timescales (stretches about 50, 500 or 5,000 minutes)")


if __name__ == "__main__":
    main()
