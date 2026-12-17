"""029b, second way: learn the spell levels in sleep.

By day she runs her counting feelings (unrest and fog, as in 029) and keeps
them as memories. Each night (every 500 moments) she looks back over all her
remembered feelings and finds the two kinds of each: two clusters of unrest
and two of fog (2-means on their logarithms). Those become the levels her
beliefs use the next day. Before her first night she uses a rough guess around
her first 200 moments (spread k). Tuned on seeds 0-9, scored on 10-39.
"""
import math
import precision as P
from learn_levels import run_learn

STEPS = P.STEPS


def two_means(v):
    v = sorted(v)
    lo, hi = v[len(v) // 4], v[3 * len(v) // 4]
    for _ in range(30):
        a = [x for x in v if abs(x - lo) <= abs(x - hi)]; b = [x for x in v if abs(x - lo) > abs(x - hi)]
        if not a or not b:
            break
        lo, hi = sum(a) / len(a), sum(b) / len(b)
    return lo, hi


def run_sleep(p, seed, trace=None):
    xs, ys, qq, rr = P.get(seed)
    h, hz, k, night = p["h"], p["hz"], p["k"], p["night"]
    a = 1 - 0.5 ** (1 / h)
    d = [ys[t] - ys[t - 1] for t in range(1, 201)]
    fog0 = max(0.05, -sum(d[i] * d[i - 1] for i in range(1, len(d))) / (len(d) - 1))
    un0 = max(0.003, sum(x * x for x in d) / len(d) - 2 * fog0)
    q_lv, r_lv = [un0 / k, un0 * k], [fog0 / k, fog0 * k]
    dd = dl = None
    mem_q, mem_r = [], []
    m, Pv = ys[0], 1.0
    pi = [0.25] * 4
    se = sur = 0.0
    for t in range(1, STEPS):
        y = ys[t]
        if t >= 2:
            d1, d0 = ys[t] - ys[t - 1], ys[t - 1] - ys[t - 2]
            dd = d1 * d1 if dd is None else dd + a * (d1 * d1 - dd)
            dl = -d1 * d0 if dl is None else dl + a * (-d1 * d0 - dl)
            fog = max(1e-3, dl); un = max(1e-4, dd - 2 * fog)
            mem_q.append(math.log(un)); mem_r.append(math.log(fog))
        if t % night == 0 and len(mem_q) > 50:      # sleep: find the two kinds of each feeling
            lq = two_means(mem_q); lr = two_means(mem_r)
            q_lv = [math.exp(lq[0]), math.exp(lq[1])]; r_lv = [math.exp(lr[0]), math.exp(lr[1])]
        prior = []
        for j in range(4):
            tot = 0.0
            for i in range(4):
                aa = (1 - hz) if i // 2 == j // 2 else hz
                bb = (1 - hz) if i % 2 == j % 2 else hz
                tot += pi[i] * aa * bb
            prior.append(tot)
        e = y - m
        L, ms, Ps = [], [], []
        for j in range(4):
            Pj = Pv + q_lv[j // 2]; var = Pj + r_lv[j % 2]
            L.append(math.exp(-e * e / (2 * var)) / math.sqrt(2 * math.pi * var))
            K = Pj / var; ms.append(m + K * e); Ps.append(Pj * (1 - K))
        ev = sum(x * y_ for x, y_ in zip(prior, L)) + 1e-300
        sur += -math.log(ev)
        pi = [x * y_ / ev for x, y_ in zip(prior, L)]
        m = sum(w * mj for w, mj in zip(pi, ms))
        Pv = sum(w * (Pj + (mj - m) ** 2) for w, mj, Pj in zip(pi, ms, Ps))
        se += (m - xs[t]) ** 2
    if trace is not None:
        trace.extend(q_lv + r_lv)
    return se / (STEPS - 1), sur / (STEPS - 1)


GRID = [{"h": h, "hz": hz, "k": k, "night": n} for h in (10, 20, 40, 80, 160) for hz in (1 / 50, 1 / 100, 1 / 200, 1 / 400, 1 / 800)
        for k in (2, 5) for n in (250, 500, 1000)]


def main():
    print("029b, second way: learning the spell levels in sleep (tuned on seeds 0-9; scored on 10-39)\n")
    sc = [sum(run_sleep(p, s)[0] for s in range(10)) / 10 for p in GRID]
    best = GRID[min(range(len(GRID)), key=lambda i: sc[i])]
    gf = min(P.GRID["filter"], key=lambda p: sum(P.run("filter", p, s)[0] for s in range(10)))
    gm = min(P.GRID["moods"], key=lambda p: sum(P.run("moods", p, s)[0] for s in range(10)))
    held = [run_sleep(best, s) for s in range(10, 40)]
    filt = [P.run("filter", gf, s) for s in range(10, 40)]
    told = [P.run("moods", gm, s) for s in range(10, 40)]

    def cmp(a, b):
        d = [x[0] - y[0] for x, y in zip(a, b)]; dm = sum(d) / 30
        return f"{dm:+.4f} (se {math.sqrt(sum((v - dm) ** 2 for v in d) / 29 / 30):.4f})"
    print(f"{'worker':<44}{'squared error':>14}{'surprise':>10}{'vs fixed filter':>22}")
    for name, v in (("fixed filter (tuned)", filt), ("two feelings, told the levels", told), ("two feelings, levels learned in sleep", held)):
        print(f"{name:<44}{sum(x[0] for x in v) / 30:14.4f}{sum(x[1] for x in v) / 30:10.3f}{'' if v is filt else cmp(v, filt):>22}")
    print(f"\nlearned in sleep vs told: {cmp(held, told)};  settings {best}")
    tr = []; run_sleep(best, 10, tr)
    print(f"levels she ended with on seed 10: change {tr[0]:.3f} / {tr[1]:.3f} (true 0.01 / 1), fog {tr[2]:.3f} / {tr[3]:.3f} (true 0.25 / 4)")


if __name__ == "__main__":
    main()
