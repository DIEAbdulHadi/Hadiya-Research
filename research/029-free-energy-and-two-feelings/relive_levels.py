"""029c: learning the spell levels by reliving her days in sleep.

Each night (every 500 moments) she relives her remembered moments (up to the
last 1,500) under different possible levels, and keeps the levels under which
her past surprised her least: the most likely levels, found one level at a
time on a grid (two sweeps). Like a newborn, she also sleeps early and often:
after moments 50, 100, 200 and 400. By day she lives with the levels from her last
night; before her first night, with a rough guess from her first moments
(as in 029b). Tuned (hazard of a spell change) on seeds 0-9, scored on 10-39.
"""
import math
import precision as P

STEPS = P.STEPS
QG = [0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1, 3, 10]
RG = [0.03, 0.06, 0.12, 0.25, 0.5, 1, 2, 4, 8, 16]


def surprise(ys, lv, hz):
    q_lv, r_lv = lv[:2], lv[2:]
    m, Pv, pi, sur = ys[0], 1.0, [0.25] * 4, 0.0
    for y in ys[1:]:
        prior = []
        for j in range(4):
            tot = 0.0
            for i in range(4):
                tot += pi[i] * ((1 - hz) if i // 2 == j // 2 else hz) * ((1 - hz) if i % 2 == j % 2 else hz)
            prior.append(tot)
        e = y - m
        L, ms, Ps = [], [], []
        for j in range(4):
            Pj = Pv + q_lv[j // 2]; var = Pj + r_lv[j % 2]
            L.append(math.exp(-e * e / (2 * var)) / math.sqrt(2 * math.pi * var))
            K = Pj / var; ms.append(m + K * e); Ps.append(Pj * (1 - K))
        ev = sum(a * b for a, b in zip(prior, L)) + 1e-300
        sur -= math.log(ev)
        pi = [a * b / ev for a, b in zip(prior, L)]
        m = sum(w * mj for w, mj in zip(pi, ms))
        Pv = sum(w * (Pj + (mj - m) ** 2) for w, mj, Pj in zip(pi, ms, Ps))
    return sur


def night(ys, lv, hz):
    lv = list(lv)
    for _ in range(2):
        for k, grid in ((0, QG), (1, QG), (2, RG), (3, RG)):
            best, bs = lv[k], None
            for g in grid:
                if (k in (0, 2) and g >= lv[k + 1]) or (k in (1, 3) and g <= lv[k - 1]):
                    continue
                trial = lv[:]; trial[k] = g
                s = surprise(ys, trial, hz)
                if bs is None or s < bs:
                    best, bs = g, s
            lv[k] = best
    return lv


def run_relive(p, seed, trace=None, errs=None):
    xs, ys, qq, rr = P.get(seed)
    hz, every, keep = p["hz"], p.get("every", 500), p.get("keep", 1500)
    d = [ys[t] - ys[t - 1] for t in range(1, 201)]
    fog0 = max(0.05, -sum(d[i] * d[i - 1] for i in range(1, len(d))) / (len(d) - 1))
    un0 = max(0.003, sum(x * x for x in d) / len(d) - 2 * fog0)
    lv = [un0 / 3, un0 * 3, fog0 / 3, fog0 * 3]
    m, Pv, pi = ys[0], 1.0, [0.25] * 4
    se = sur = 0.0
    for t in range(1, STEPS):
        if t % every == 0 or (p.get("young") and t in (50, 100, 200, 400)):
            lv = night(ys[max(0, t - keep):t], lv, hz)
            if trace is not None:
                trace.append((t, lv[:]))
        y = ys[t]
        prior = []
        for j in range(4):
            tot = 0.0
            for i in range(4):
                tot += pi[i] * ((1 - hz) if i // 2 == j // 2 else hz) * ((1 - hz) if i % 2 == j % 2 else hz)
            prior.append(tot)
        e = y - m
        L, ms, Ps = [], [], []
        for j in range(4):
            Pj = Pv + lv[j // 2]; var = Pj + lv[2 + j % 2]
            L.append(math.exp(-e * e / (2 * var)) / math.sqrt(2 * math.pi * var))
            K = Pj / var; ms.append(m + K * e); Ps.append(Pj * (1 - K))
        ev = sum(a * b for a, b in zip(prior, L)) + 1e-300
        sur -= math.log(ev)
        pi = [a * b / ev for a, b in zip(prior, L)]
        m = sum(w * mj for w, mj in zip(pi, ms))
        Pv = sum(w * (Pj + (mj - m) ** 2) for w, mj, Pj in zip(pi, ms, Ps))
        se += (m - xs[t]) ** 2
        if errs is not None:
            errs.append((m - xs[t]) ** 2)
    return se / (STEPS - 1), sur / (STEPS - 1)


GRID = [{"hz": hz, "keep": 5000, "young": True} for hz in (1 / 100, 1 / 200, 1 / 400, 1 / 800)]


def job(args):
    p, s = args
    return run_relive(p, s)


def main():
    from multiprocessing import Pool
    print("029c: learning the spell levels by reliving her days in sleep (tuned on seeds 0-9; scored on 10-39)\n")
    with Pool(4) as pool:
        out = pool.map(job, [(p, s) for p in GRID for s in range(10)])
        sc = [sum(o[0] for o in out[i * 10:(i + 1) * 10]) / 10 for i in range(len(GRID))]
        best = GRID[min(range(len(GRID)), key=lambda i: sc[i])]
        held = pool.map(job, [(best, s) for s in range(10, 40)])
    gf = min(P.GRID["filter"], key=lambda p: sum(P.run("filter", p, s)[0] for s in range(10)))
    gm = min(P.GRID["moods"], key=lambda p: sum(P.run("moods", p, s)[0] for s in range(10)))
    filt = [P.run("filter", gf, s) for s in range(10, 40)]
    told = [P.run("moods", gm, s) for s in range(10, 40)]

    def cmp(a, b):
        d = [x[0] - y[0] for x, y in zip(a, b)]; dm = sum(d) / 30
        return f"{dm:+.4f} (se {math.sqrt(sum((v - dm) ** 2 for v in d) / 29 / 30):.4f})"
    print(f"{'worker':<44}{'squared error':>14}{'surprise':>10}{'vs fixed filter':>22}")
    for name, v in (("fixed filter (tuned)", filt), ("two feelings, told the levels", told), ("two feelings, levels from reliving", held)):
        print(f"{name:<44}{sum(x[0] for x in v) / 30:14.4f}{sum(x[1] for x in v) / 30:10.3f}{'' if v is filt else cmp(v, filt):>22}")
    print(f"\nreliving vs told: {cmp(held, told)};  settings {best}")
    tr = []; run_relive(best, 10, tr)
    for t, lv in tr[::3] + tr[-1:]:
        print(f"  seed 10 after night at moment {t}: change {lv[0]} / {lv[1]} (true 0.01 / 1), fog {lv[2]} / {lv[3]} (true 0.25 / 4)")




def second_half():
    """After she has lived through every kind of spell: moments 2,500 to 5,000."""
    from multiprocessing import Pool
    best = {"hz": 0.00125, "keep": 5000, "young": True}
    gf = min(P.GRID["filter"], key=lambda p: sum(P.run("filter", p, s)[0] for s in range(10)))
    gm = min(P.GRID["moods"], key=lambda p: sum(P.run("moods", p, s)[0] for s in range(10)))
    with Pool(4) as pool:
        rel = pool.map(_half, [(best, s) for s in range(10, 40)])
    fil, tol = [], []
    for s in range(10, 40):
        e = P.trace("filter", gf, s); fil.append(sum(e[2499:]) / len(e[2499:]))
        e = []; P.run_moods(gm, s, e); tol.append(sum(e[2499:]) / len(e[2499:]))

    def c(a, b):
        d = [x - y for x, y in zip(a, b)]; dm = sum(d) / 30
        return f"{dm:+.4f} (se {math.sqrt(sum((v - dm) ** 2 for v in d) / 29 / 30):.4f})"
    print("\nSecond half of life only (moments 2,500-5,000), squared error:")
    print(f"  fixed filter {sum(fil)/30:.4f}; told the levels {sum(tol)/30:.4f}; levels from reliving {sum(rel)/30:.4f}")
    print(f"  reliving vs fixed filter {c(rel, fil)};  reliving vs told {c(rel, tol)}")


def _half(args):
    p, s = args
    e = []; run_relive(p, s, None, e)
    return sum(e[2499:]) / len(e[2499:])


if __name__ == "__main__":
    main()
    second_half()
