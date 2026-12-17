"""029: the Free Energy Principle and two feelings (unrest and fog).

Friston (Nature Reviews Neuroscience, 2010): living systems act to minimise
surprise (free energy) about what they sense. In predictive processing, how
much a prediction error should change a belief depends on its precision: how
much the senses can be trusted, against how fast the world is changing.

A being cannot see that directly. A big error can mean the world moved (learn
faster) or her senses are foggy (learn slower). Our theory: she keeps two
feelings, read from how her observations move:
  unrest  how fast the world is changing
  fog     how unreliable her senses are
For a hidden level x that drifts (x' = x + change, change variance q) and is
sensed with noise (y = x + noise, noise variance r), the step-to-step changes
of what she senses, d = y_t - y_(t-1), satisfy
  mean(d*d) = q + 2r      and      mean(d_t * d_(t-1)) = -r
So fog = -running mean of d_t*d_(t-1), unrest = running mean of d*d - 2*fog,
each a feeling with a half-life. She then weighs each error by unrest against
fog (a Kalman filter fed by her feelings).

World: 5,000 steps. The world switches between calm (q = 0.01) and turbulent
(q = 1) spells, and, independently, her senses switch between clear (r = 0.25)
and foggy (r = 4) spells. Spells last about 200 steps.
Workers:
  fixed rate      belief += a * error (a tuned)
  fixed filter    a Kalman filter with tuned constant q and r
  one feeling     surprise only: q from a running mean of squared errors
                  minus a tuned r (cannot tell change from fog)
  two feelings, by counting   unrest and fog as above (half-life tuned)
  two feelings, as beliefs    unrest = how sure she is the world is in a
                  turbulent spell, fog = how sure her senses are in a foggy
                  one; both updated each step from how well each kind of
                  moment explains her latest error (she knows the kinds of
                  spells she has lived through; how often they change is tuned)
  knows the truth a Kalman filter told the true q and r every step (ceiling)
Score: mean squared error of her belief about x, and mean surprise
(-log predictive density) where the worker has a predictive spread.
Tuned on seeds 0-9 (grid), scored on 10-39, paired se.
Python 3, standard library only:  python precision.py > results.txt
"""
import math
import random

STEPS = 5000
Q = (0.01, 1.0)
R = (0.25, 4.0)


def world(seed):
    rng = random.Random(seed)
    x, qs, rs = 0.0, 0, 0
    xs, ys, qq, rr = [], [], [], []
    for _ in range(STEPS):
        if rng.random() < 1 / 200:
            qs = 1 - qs
        if rng.random() < 1 / 200:
            rs = 1 - rs
        x += rng.gauss(0, math.sqrt(Q[qs]))
        y = x + rng.gauss(0, math.sqrt(R[rs]))
        xs.append(x); ys.append(y); qq.append(Q[qs]); rr.append(R[rs])
    return xs, ys, qq, rr


W = {}


def get(seed):
    if seed not in W:
        W[seed] = world(seed)
    return W[seed]


def run(worker, p, seed):
    if worker == "moods":
        return run_moods(p, seed)
    xs, ys, qq, rr = get(seed)
    m, P = ys[0], 1.0
    se = sur = 0.0
    n_sur = 0
    prev_y = prev_d = None
    S = 1.0
    dd = 1.0
    dlag = 0.0
    for t in range(1, STEPS):
        y = ys[t]
        if worker == "fixed":
            e = y - m
            m += p["a"] * e
            se += (m - xs[t]) ** 2
            continue
        # choose q, r for this step
        if worker == "filter":
            q, r = p["q"], p["r"]
        elif worker == "oracle":
            q, r = qq[t], rr[t]
        elif worker == "one":
            r = p["r"]
            q = max(1e-4, S - r - P)
        else:  # two feelings
            r = max(0.01, -dlag)
            q = max(1e-4, dd - 2 * r)
        P += q
        e = y - m
        var = P + r
        sur += 0.5 * math.log(2 * math.pi * var) + e * e / (2 * var)
        n_sur += 1
        K = P / var
        m += K * e
        P *= (1 - K)
        se += (m - xs[t]) ** 2
        # update feelings
        if worker == "one":
            k = 1 - 0.5 ** (1 / p["h"])
            S += k * (e * e - S)
        if worker == "two" and prev_y is not None:
            d = y - prev_y
            k = 1 - 0.5 ** (1 / p["h"])
            dd += k * (d * d - dd)
            if prev_d is not None:
                dlag += k * (d * prev_d - dlag)
            prev_d = d
        prev_y = y
    return se / (STEPS - 1), (sur / n_sur if n_sur else float("nan"))


REGIMES = [(q, r) for q in Q for r in R]


def run_moods(p, seed, record=None):
    """Feelings as beliefs about which kind of moment this is: P(turbulent), P(foggy)."""
    xs, ys, qq, rr = get(seed)
    m, P = ys[0], 1.0
    pi = [0.25] * 4
    hz = p["hz"]
    f = p.get("off", 1.0)  # her remembered spell levels, pulled toward each other by this factor
    regimes = [(q, r) for q in (Q[0] * f, Q[1] / f) for r in (R[0] * f, R[1] / f)]
    se = sur = 0.0
    for t in range(1, STEPS):
        y = ys[t]
        # each of the two feelings may flip on its own with hazard hz
        prior = []
        for j in range(4):
            tot = 0.0
            for i in range(4):  # regimes are ordered (q index, r index); compare indices, not values
                a = (1 - hz) if i // 2 == j // 2 else hz
                b = (1 - hz) if i % 2 == j % 2 else hz
                tot += pi[i] * a * b
            prior.append(tot)
        e = y - m
        L, ms, Ps = [], [], []
        for (qj, rj) in regimes:
            Pj = P + qj
            var = Pj + rj
            L.append(math.exp(-e * e / (2 * var)) / math.sqrt(2 * math.pi * var))
            K = Pj / var
            ms.append(m + K * e)
            Ps.append(Pj * (1 - K))
        ev = sum(a * b for a, b in zip(prior, L)) + 1e-300
        sur += -math.log(ev)
        pi = [a * b / ev for a, b in zip(prior, L)]
        m = sum(w * mj for w, mj in zip(pi, ms))
        P = sum(w * (Pj + (mj - m) ** 2) for w, mj, Pj in zip(pi, ms, Ps))
        err = (m - xs[t]) ** 2
        se += err
        if record is not None:
            record.append(err)
    return se / (STEPS - 1), sur / (STEPS - 1)


GRID = {
    "fixed": [{"a": a} for a in (0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.7, 0.9)],
    "filter": [{"q": q, "r": r} for q in (0.003, 0.01, 0.03, 0.1, 0.3, 1, 3) for r in (0.1, 0.25, 0.5, 1, 2, 4, 8)],
    "one": [{"r": r, "h": h} for r in (0.1, 0.25, 0.5, 1, 2, 4, 8) for h in (5, 10, 20, 40, 80, 160)],
    "two": [{"h": h} for h in (5, 10, 20, 40, 60, 80, 120, 160, 240, 400, 600, 900, 1500, 3000)],
    "moods": [{"hz": hz} for hz in (1 / 25, 1 / 50, 1 / 100, 1 / 200, 1 / 400, 1 / 800, 1 / 1600)],
    "oracle": [{}],
}
NAMES = {"fixed": "fixed rate", "filter": "fixed filter (tuned)", "one": "one feeling (surprise)",
         "two": "two feelings, by counting", "moods": "two feelings, as beliefs", "oracle": "knows the truth (ceiling)"}


def main():
    print("029: two feelings for precision (tuned on seeds 0-9 by mean squared error; scored on 10-39)")
    xs, ys, qq, rr = get(0)
    d = [ys[t] - ys[t - 1] for t in range(1, STEPS)]
    calm_clear = [t for t in range(2, STEPS) if qq[t] == Q[0] and rr[t] == R[0] and qq[t - 1] == Q[0] and rr[t - 1] == R[0] and rr[t - 2] == R[0]]
    lag = sum(d[t - 1] * d[t - 2] for t in calm_clear) / len(calm_clear)
    print(f"sanity: in calm, clear spells mean(d_t*d_(t-1)) = {lag:.3f} (theory: -r = -0.25)\n")
    best = {}
    for w, grid in GRID.items():
        sc = [sum(run(w, p, s)[0] for s in range(10)) / 10 for p in grid]
        best[w] = grid[min(range(len(grid)), key=lambda i: sc[i])]
    held = {w: [run(w, best[w], s) for s in range(10, 40)] for w in GRID}
    ref = [h[0] for h in held["filter"]]
    print(f"{'worker':<30}{'squared error':>14}{'vs fixed filter':>22}{'surprise':>10}   settings")
    for w in GRID:
        mse = [h[0] for h in held[w]]
        sur = [h[1] for h in held[w]]
        mu = sum(mse) / 30
        dl = [a - b for a, b in zip(mse, ref)]
        dm = sum(dl) / 30
        dse = math.sqrt(sum((v - dm) ** 2 for v in dl) / 29 / 30)
        cmp = "" if w == "filter" else f"{dm:+.4f} (se {dse:.4f})"
        s = sum(sur) / 30
        print(f"{NAMES[w]:<30}{mu:14.4f}{cmp:>22}{(s if s == s else float('nan')):10.3f}   {best[w]}")
    print("\nIf her memory of the kinds of spells is off (levels pulled toward each other), same tuned hz:")
    for f in (2, 4):
        v = [run_moods(dict(best["moods"], off=f), s) for s in range(10, 40)]
        dl = [a[0] - b for a, b in zip(v, ref)]
        dm = sum(dl) / 30
        dse = math.sqrt(sum((x - dm) ** 2 for x in dl) / 29 / 30)
        print(f"  levels off by {f}x: squared error {sum(a[0] for a in v) / 30:.4f}   vs fixed filter {dm:+.4f} (se {dse:.4f})   surprise {sum(a[1] for a in v) / 30:.3f}")
    # where the gain comes from: fog spells while the world is calm
    print("\nSquared error by spell (held-out seeds), where each spell type is at least 20 steps in:")
    for w in ("filter", "one", "two", "moods", "oracle"):
        cells = {}
        for s in range(10, 40):
            xs, ys, qq, rr = get(s)
            if w == "moods":
                errs = []
                run_moods(best[w], s, errs)
            else:
                errs = trace(w, best[w], s)
            run_q = run_r = 0
            for t in range(1, STEPS):
                run_q = run_q + 1 if qq[t] == qq[t - 1] else 0
                run_r = run_r + 1 if rr[t] == rr[t - 1] else 0
                if run_q >= 20 and run_r >= 20:
                    key = ("calm" if qq[t] == Q[0] else "turbulent") + "/" + ("clear" if rr[t] == R[0] else "foggy")
                    a = cells.setdefault(key, [0.0, 0])
                    a[0] += errs[t - 1]
                    a[1] += 1
        print(f"  {NAMES[w]:<28}" + "  ".join(f"{k} {v[0] / v[1]:.3f}" for k, v in sorted(cells.items())))


def trace(worker, p, seed):
    """Per-step squared errors (re-runs the filter and records them)."""
    out = []
    xs, ys, qq, rr = get(seed)
    m, P = ys[0], 1.0
    prev_y = prev_d = None
    S, dd, dlag = 1.0, 1.0, 0.0
    for t in range(1, STEPS):
        y = ys[t]
        if worker == "filter":
            q, r = p["q"], p["r"]
        elif worker == "oracle":
            q, r = qq[t], rr[t]
        elif worker == "one":
            r = p["r"]
            q = max(1e-4, S - r - P)
        else:
            r = max(0.01, -dlag)
            q = max(1e-4, dd - 2 * r)
        P += q
        e = y - m
        K = P / (P + r)
        m += K * e
        P *= (1 - K)
        out.append((m - xs[t]) ** 2)
        if worker == "one":
            k = 1 - 0.5 ** (1 / p["h"])
            S += k * (e * e - S)
        if worker == "two" and prev_y is not None:
            d = y - prev_y
            k = 1 - 0.5 ** (1 / p["h"])
            dd += k * (d * d - dd)
            if prev_d is not None:
                dlag += k * (d * prev_d - dlag)
            prev_d = d
        prev_y = y
    return out


if __name__ == "__main__":
    main()
