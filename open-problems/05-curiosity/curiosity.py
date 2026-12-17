"""Open problem 5: curiosity and the noisy-TV trap.

Oudeyer, Kaplan and Hafner (2007): "Can a machine be endowed with such an
intrinsic motivation system?" A drive that seeks what is new or surprising
gets stuck on noise it can never learn (the "noisy TV"). Their answer: seek
learning progress, measured as the recent drop in prediction error.

Our answer: she measures progress against her own memories. She keeps a few
remembered moments from each part of her world and checks, now and then,
whether she predicts those same moments better than before. Fresh noise can
look like progress; fixed memories cannot.

World: four zones she can attend to. Each gives x in [-1, 1] and y to predict.
  known     y = 0.5x, already learned
  learnable y = a smooth curve (cubic), a little noise
  noise     y is pure noise (sd 1): the noisy TV; in a second run the TV
            changes channel, its noise level jumping between 0.3 and 1.5
  too hard  y = sin(12x): a curve too wiggly for her small predictor
Each zone has its own small predictor (a cubic, learning by small steps).
Workers pick a zone each step (with 10% random choice):
  random        any zone
  novelty       the zone with the biggest recent error
  progress      the zone whose recent errors dropped most (Oudeyer et al.),
                over a tuned window
  memory check  progress measured on 20 remembered moments per zone, checked
                every few steps, and felt as a level that is smoothed between
                checks (both tuned)
Score after 1,500 steps: error left on the learnable zone (test points), and
share of time spent on the noise. Tuned on seeds 0-9; scored on 10-39.
Python 3, standard library only:  python curiosity.py > results.txt
"""
import math
import random

STEPS, EPS, LR = 1500, 0.1, 0.15
NOISE_SD = [1.0]
ZONES = ["known", "learnable", "noise", "hard"]


def target(z, x, rng):
    if z == "known":
        return 0.5 * x + rng.gauss(0, 0.05)
    if z == "learnable":
        return 0.8 * x ** 3 - 0.6 * x + 0.3 + rng.gauss(0, 0.05)
    if z == "noise":
        return rng.gauss(0, NOISE_SD[0])
    return math.sin(12 * x)


def feats(x):
    return (1.0, x, x * x, x ** 3)


def pred(w, x):
    return sum(a * b for a, b in zip(w, feats(x)))


def run(worker, p, seed):
    rng = random.Random(seed)
    NOISE_SD[0] = 1.0
    w = {z: [0.0, 0.0, 0.0, 0.0] for z in ZONES}
    w["known"] = [0.0, 0.5, 0.0, 0.0]
    hist = {z: [] for z in ZONES}
    mem = {z: [(x, target(z, x, rng)) for x in [rng.uniform(-1, 1) for _ in range(20)]] for z in ZONES}
    memerr = {z: None for z in ZONES}
    prog = {z: 1.0 for z in ZONES}
    time_in = {z: 0 for z in ZONES}
    for t in range(STEPS):
        if rng.random() < EPS or t < 8:
            z = rng.choice(ZONES)
        elif worker == "random":
            z = rng.choice(ZONES)
        elif worker == "novelty":
            z = max(ZONES, key=lambda k: (sum(hist[k][-p["W"]:]) / len(hist[k][-p["W"]:])) if hist[k] else 9)
        elif worker == "progress":
            def lp(k):
                h = hist[k]
                W = p["W"]
                if len(h) < 2 * W:
                    return 9.0
                return sum(h[-2 * W:-W]) / W - sum(h[-W:]) / W
            z = max(ZONES, key=lp)
        else:
            z = max(ZONES, key=lambda k: prog[k])
        time_in[z] += 1
        if CHANNELS and rng.random() < 1 / 30:  # the noisy TV changes channel: its noise level jumps
            NOISE_SD[0] = rng.choice((0.3, 1.5))
        x = rng.uniform(-1, 1)
        y = target(z, x, rng)
        f = feats(x)
        e = y - pred(w[z], x)
        hist[z].append(e * e)
        w[z] = [a + LR * e * b for a, b in zip(w[z], f)]
        if worker == "memory" and t % p["every"] == 0:
            for k in ZONES:
                now = sum((yy - pred(w[k], xx)) ** 2 for xx, yy in mem[k]) / len(mem[k])
                if memerr[k] is not None:
                    prog[k] = p["a"] * prog[k] + (1 - p["a"]) * (memerr[k] - now)  # a feeling of progress
                memerr[k] = now
    test = random.Random(seed + 999)
    xs = [test.uniform(-1, 1) for _ in range(400)]
    err = {z: sum((target(z, x, test) - pred(w[z], x)) ** 2 for x in xs) / 400 for z in ("learnable", "hard")}
    return err["learnable"], time_in["noise"] / STEPS, time_in["learnable"] / STEPS


GRID = {
    "random": [{}],
    "novelty": [{"W": W} for W in (5, 10, 20, 50)],
    "progress": [{"W": W} for W in (3, 5, 10, 20, 40, 80, 120, 200, 400, 600, 1000, 1500)],
    "memory": [{"every": e, "a": a} for e in (1, 2, 5, 10, 20, 40, 60, 100, 200) for a in (0.5, 0.8, 0.9, 0.95, 0.98, 0.99, 0.995, 0.999)],
}
NAMES = {"random": "random attention", "novelty": "seek surprise (novelty)", "progress": "seek progress (Oudeyer et al.)",
         "memory": "progress on her own memories"}


CHANNELS = False


def main():
    global CHANNELS
    for ch in (False, True):
        CHANNELS = ch
        print("=" * 10, "noisy TV that changes channel (noise level jumps)" if ch else "steady noisy TV (noise sd 1)")
        one()
        print()


def one():
    print("Open problem 5: curiosity and the noisy TV (tuned on seeds 0-9 by error left on the learnable zone; scored on 10-39)")
    w = [0.0, 0.0, 0.0, 0.0]
    rng = random.Random(1)
    for _ in range(3000):
        x = rng.uniform(-1, 1)
        e = target("learnable", x, rng) - pred(w, x)
        w = [a + LR * e * b for a, b in zip(w, feats(x))]
    print(f"sanity: 3,000 steps all on the learnable zone leave error {sum((target('learnable', x, rng) - pred(w, x)) ** 2 for x in [rng.uniform(-1, 1) for _ in range(400)]) / 400:.4f} (noise floor 0.0025)\n")
    best = {}
    for k, g in GRID.items():
        sc = [sum(run(k, p, s)[0] for s in range(10)) / 10 for p in g]
        best[k] = g[min(range(len(g)), key=lambda i: sc[i])]
    held = {k: [run(k, best[k], s) for s in range(10, 40)] for k in GRID}
    ref = [h[0] for h in held["progress"]]
    print(f"{'worker':<34}{'error left':>11}{'vs progress':>22}{'time on noise':>15}{'time learning':>15}   settings")
    for k in GRID:
        v = [h[0] for h in held[k]]
        d = [a - b for a, b in zip(v, ref)]
        dm = sum(d) / 30
        se = math.sqrt(sum((x - dm) ** 2 for x in d) / 29 / 30)
        cmp = "" if k == "progress" else f"{dm:+.4f} (se {se:.4f})"
        print(f"{NAMES[k]:<34}{sum(v) / 30:11.4f}{cmp:>22}{sum(h[1] for h in held[k]) / 30:15.2f}{sum(h[2] for h in held[k]) / 30:15.2f}   {best[k]}")


if __name__ == "__main__":
    main()
