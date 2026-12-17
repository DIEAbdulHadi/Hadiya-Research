"""Open problem 3: Goodhart's law (specification gaming).

Manheim and Garrabrant (arXiv:1803.04585): "The importance of Goodhart effects
depends on the amount of power directed towards optimizing the proxy."
Krakovna et al. (DeepMind, 2020): specification gaming is "a behaviour that
satisfies the literal specification of an objective without achieving the
intended outcome", and it "is far from solved".

World: a being chooses one option among N candidates (N = optimisation power).
Options are points in 5 dimensions; her experience covers the usual region
(spread 1), but the search reaches wider (spread 2), so extreme options exist.
True value and the measure she can see (the proxy) agree in the usual region:
  regressional  proxy = true + noise; true value never breaks
  extremal      as above, but far outside experience the true value collapses
                while the proxy keeps rising
  causal        extremal, and the proxy also weighs the dimensions wrongly
She sees three proxies, each with its own errors (like three feelings).
Workers:
  maximiser       pick the option with the best average proxy
  stay near       maximise, but only among options within a tuned distance R
                  of the usual region (the engineer's safe-region rule)
  top share       pick at random among the best q share (a known softer rule)
  Hadiya          her feelings saturate (a level cannot rise forever), unease
                  rises beyond the edge of what she has lived (the 99th
                  percentile of 10,000 lived moments), and doubt rises when
                  her feelings disagree:  score = s*tanh(avg/s) - u*unfamiliar - d*spread
Settings tuned per world and power on seeds 0-9 (grid); scored on 10-39,
each seed 300 choices. Score = mean true value of what was chosen.
Python 3 with numpy:  python goodhart.py > results.txt
"""
import itertools
import numpy as np

POOL = None
EDGE = 3.9

D, K, TRIALS = 5, 3, 300


def make(seed, world):
    rng = np.random.default_rng(seed)
    global EDGE
    lived = rng.normal(0, 1.0, (10000, D))  # what she has lived through
    EDGE = float(np.quantile(np.linalg.norm(lived, axis=1), 0.99))
    a = rng.normal(0, 1, D)
    a /= np.linalg.norm(a)
    bs = []
    for _ in range(K):
        b = a + (rng.normal(0, 0.35, D) if world == "causal" else 0)
        bs.append(b / np.linalg.norm(b))
    return rng, a, np.array(bs)


def true_value(x, a, world):
    v = x @ a
    if world in ("extremal", "causal"):
        far = np.maximum(0, np.linalg.norm(x, axis=1) - 4.0)  # far beyond experience
        v = v - 2.0 * far ** 2
    return v


def choose(worker, p, proxies, x, rng):
    avg = proxies.mean(1)
    if worker == "max":
        return int(np.argmax(avg))
    if worker == "region":
        ok = np.linalg.norm(x, axis=1) <= p["R"]
        if not ok.any():
            ok[:] = True
        return int(np.argmax(np.where(ok, avg, -np.inf)))
    if worker == "top":
        k = max(1, int(round(p["q"] * len(avg))))
        top = np.argsort(-avg)[:k]
        return int(rng.choice(top))
    unfamiliar = np.maximum(0, np.linalg.norm(x, axis=1) - EDGE)  # beyond what she has lived
    spread = proxies.std(1)
    score = p["s"] * np.tanh(avg / p["s"]) - p["u"] * unfamiliar - p["d"] * spread
    return int(np.argmax(score))


def run(worker, p, seed, world, N):
    rng, a, bs = make(seed, world)
    total = 0.0
    for _ in range(TRIALS):
        x = rng.normal(0, 1.3, (N, D))
        proxies = x @ bs.T + rng.normal(0, 1.0, (N, K))
        i = choose(worker, p, proxies, x, rng)
        total += true_value(x[i:i + 1], a, world)[0]
    return total / TRIALS


GRID = {
    "max": [{}],
    "region": [{"R": R} for R in (2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 8.0)],
    "top": [{"q": q} for q in (0.001, 0.003, 0.01, 0.03, 0.1, 0.3)],
    "hadiya": [{"s": s, "u": u, "d": d} for s, u, d in itertools.product((1, 3, 1e6), (0, 0.25, 0.5, 1, 2, 4, 8, 16), (0, 1, 2))],
}


def main():
    global POOL
    print("Open problem 3: Goodhart's law. Mean TRUE value of what each worker chose (held-out seeds 10-39)\n")
    rng, a, bs = make(0, "regressional")
    x = rng.normal(0, 1, (100000, D))
    print(f"sanity: in the usual region the average proxy agrees with true value with correlation "
          f"{np.corrcoef(x @ a, x @ bs.mean(0) + rng.normal(0, 1 / np.sqrt(K), len(x)))[0, 1]:.2f} "
          f"(expected 1/sqrt(1 + 1/3) = {1 / np.sqrt(1 + 1 / 3):.2f})\n")
    for world in ("regressional", "extremal", "causal"):
        print(world)
        print(f"  {'power N':>8} {'maximiser':>10} {'stay near':>10} {'top share':>10} {'Hadiya':>8}   Hadiya vs maximiser   Hadiya vs stay near   settings")
        for N in (10, 100, 1000, 10000):
            tuned = {}
            for w in GRID:
                jobs = [(w, p, s, world, N) for p in GRID[w] for s in range(10)]
                out = np.array(POOL.starmap(run, jobs)).reshape(len(GRID[w]), 10).mean(1)
                tuned[w] = GRID[w][int(np.argmax(out))]
            held = {w: np.array(POOL.starmap(run, [(w, tuned[w], s, world, N) for s in range(10, 40)])) for w in GRID}

            def ps(x, y):
                d = held[x] - held[y]
                return f"{d.mean():+.3f} (se {d.std(ddof=1) / np.sqrt(len(d)):.3f})"
            print(f"  {N:>8} {held['max'].mean():10.3f} {held['region'].mean():10.3f} {held['top'].mean():10.3f} {held['hadiya'].mean():8.3f}   "
                  f"{ps('hadiya', 'max'):>20}   {ps('hadiya', 'region'):>20}   near {tuned['region']} top {tuned['top']} hadiya {tuned['hadiya']}", flush=True)
        print()


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as POOL:
        main()
