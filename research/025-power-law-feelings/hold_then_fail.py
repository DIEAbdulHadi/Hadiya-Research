"""025e: a feeling carried by a device that holds, then fails.

Article 024 (draft 2) found an ion-trapping organic transistor that holds its
state for hours to days, but its paper does not say how the state ends. If a
feeling is carried by a device that stays "on" and then drops at a random
moment, how much does that randomness cost, compared with a clean counter?

World: 025d's (old trouble sleeps and returns; 014's contexts and learned links).
Workers:
  forming timers   after a found mistake, check the next n tasks in the context
                   (a clean, exact counter)
  device carrier   after a found mistake, set a device in the context; check
                   while it still holds. It holds for a random time with a
                   Weibull distribution of scale L minutes and shape m:
                   m = 1 fails at any moment (memoryless), m = 3 usually lasts
                   near L, m = 10 almost exactly L
Each worker gets the same 300 random joint settings (the tuning rule from 025),
on seeds 0-9; the best is scored on seeds 10-39. For the device, m is fixed per
row so the cost of each kind of randomness shows.
Python 3, standard library only:  python hold_then_fail.py > results_hold.txt
"""
import math
import random
import returning as r

C = r.C


def run_device(p, seed):
    rnd = random.Random(seed + 4242)
    dev = random.Random(seed + 999)
    until = [-1.0] * C
    W = [[0] * C for _ in range(C)]
    recent, cost = [], 0
    for t, (c, wrong) in enumerate(r.WORLDS[seed]):
        check = until[c] > t or rnd.random() < p["base"]
        if not check:
            cost += r.MISS if wrong else 0
            continue
        cost += r.CHECK
        if not wrong:
            continue
        recent = [(tt, d) for tt, d in recent if t - tt <= p["T"]]
        for _, d in recent:
            if d != c:
                W[c][d] += 1
                W[d][c] += 1
        recent.append((t, c))
        row = W[c]
        top = max(row) or 1
        for d in [c] + [d for d in range(C) if d != c and row[d] >= p["a"] * top]:
            until[d] = max(until[d], t + dev.weibullvariate(p["L"], p["m"]))
    return cost


def main():
    print("025e: hold-then-fail device as a feeling carrier (300 random joint settings each; held-out seeds 10-39)\n")
    rng = random.Random(26)
    common = r.SPACE["common"]
    best = None
    for _ in range(300):
        p = dict({k: rng.choice(v) for k, v in common.items()}, n=rng.choice(r.SPACE["forming timers"]["n"]))
        c = sum(r.run("forming timers", p, s) for s in range(10)) / 10
        if best is None or c < best[0]:
            best = (c, p)
    ref = [r.run("forming timers", best[1], s) for s in range(10, 40)]
    print(f"{'forming timers (exact)':<30} held-out {sum(ref) / 30:8.0f}   {best[1]}")
    for m in (1, 3, 10):
        best = None
        for _ in range(300):
            p = dict({k: rng.choice(v) for k, v in common.items()}, L=rng.choice([10, 25, 50, 100, 200, 400, 800, 1600, 3200]), m=m)
            c = sum(run_device(p, s) for s in range(10)) / 10
            if best is None or c < best[0]:
                best = (c, p)
        held = [run_device(best[1], s) for s in range(10, 40)]
        d = [x - y for x, y in zip(held, ref)]
        mu = sum(d) / len(d)
        se = math.sqrt(sum((v - mu) ** 2 for v in d) / (len(d) - 1) / len(d))
        print(f"{'device, shape m = ' + str(m):<30} held-out {sum(held) / 30:8.0f}   vs exact counter {mu:+.0f} (se {se:.0f})   {best[1]}", flush=True)


if __name__ == "__main__":
    main()
