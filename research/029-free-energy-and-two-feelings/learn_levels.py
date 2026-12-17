"""029b: can she learn the levels of her spells from her own life?

In 029, "two feelings, as beliefs" was told the true levels of change and of
fog for her kinds of spells (calm 0.01, turbulent 1; clear 0.25, foggy 4).
When those levels were off by 2x, her gain vanished. Here she is not told
them. She starts from rough guesses made from her first 200 moments (her
counting feelings: fog = -mean(d_t*d_(t-1)), unrest = mean(d*d) - 2*fog,
spread up and down by a factor k), then keeps learning the levels as she
lives: each moment, every kind of spell earns a share of what she saw, in
proportion to how sure she is that she was in it (an online, weighted
average, in the manner of expectation-maximisation), starting from n0
pretend moments at her first guess.
Tuned on seeds 0-9, scored on 10-39 against the fixed filter and against the
version that was told the levels.
"""
import math
import precision as P

STEPS, Q, R = P.STEPS, P.Q, P.R


def run_learn(p, seed, trace=None):
    xs, ys, qq, rr = P.get(seed)
    d = [ys[t] - ys[t - 1] for t in range(1, 201)]
    fog0 = max(0.05, -sum(d[i] * d[i - 1] for i in range(1, len(d))) / (len(d) - 1))
    un0 = max(0.003, sum(x * x for x in d) / len(d) - 2 * fog0)
    k, n0, hz = p["k"], p["n0"], p["hz"]
    q_lv = [un0 / k, un0 * k]; r_lv = [fog0 / k, fog0 * k]
    Sr = [n0 * v for v in r_lv]; Wr = [n0, n0]
    Sq = [n0 * (v + 2 * fog0) for v in q_lv] if p.get("way", "moments") == "moments" else [n0 * v for v in q_lv]
    Wq = [n0, n0]
    m, Pv = ys[0], 1.0
    pi = [0.25] * 4
    se = sur = 0.0
    for t in range(1, STEPS):
        y = ys[t]
        prior = []
        for j in range(4):
            tot = 0.0
            for i in range(4):
                a = (1 - hz) if i // 2 == j // 2 else hz
                b = (1 - hz) if i % 2 == j % 2 else hz
                tot += pi[i] * a * b
            prior.append(tot)
        e = y - m
        L, ms, Ps = [], [], []
        for j in range(4):
            qj, rj = q_lv[j // 2], r_lv[j % 2]
            Pj = Pv + qj; var = Pj + rj
            L.append(math.exp(-e * e / (2 * var)) / math.sqrt(2 * math.pi * var))
            K = Pj / var
            ms.append(m + K * e); Ps.append(Pj * (1 - K))
        ev = sum(a * b for a, b in zip(prior, L)) + 1e-300
        sur += -math.log(ev)
        pi = [a * b / ev for a, b in zip(prior, L)]
        # learn the levels: each kind of spell earns what it would have seen, weighted by her belief in it
        if t >= 2:
            d1, d0 = ys[t] - ys[t - 1], ys[t - 1] - ys[t - 2]
            for j in range(4):
                w = pi[j]
                if p.get("way", "moments") == "moments":
                    # her counting feelings, but counted separately for each kind of spell
                    Sr[j % 2] += w * (-d1 * d0); Wr[j % 2] += w
                    Sq[j // 2] += w * (d1 * d1); Wq[j // 2] += w
                else:
                    Sq[j // 2] += w * ((ms[j] - m) ** 2 + Ps[j]); Wq[j // 2] += w
                    Sr[j % 2] += w * ((y - ms[j]) ** 2 + Ps[j]); Wr[j % 2] += w
            if p.get("way", "moments") == "moments":
                r_lv = sorted([max(1e-3, Sr[0] / Wr[0]), max(1e-3, Sr[1] / Wr[1])])
                rbar = (Sr[0] + Sr[1]) / (Wr[0] + Wr[1])
                q_lv = sorted([max(1e-4, Sq[0] / Wq[0] - 2 * rbar), max(1e-4, Sq[1] / Wq[1] - 2 * rbar)])
            else:
                q_lv = sorted([max(1e-4, Sq[0] / Wq[0]), max(1e-4, Sq[1] / Wq[1])])
                r_lv = sorted([max(1e-3, Sr[0] / Wr[0]), max(1e-3, Sr[1] / Wr[1])])
        mnew = sum(w * mj for w, mj in zip(pi, ms))
        Pv = sum(w * (Pj + (mj - mnew) ** 2) for w, mj, Pj in zip(pi, ms, Ps))
        m = mnew
        se += (m - xs[t]) ** 2
    if trace is not None:
        trace.extend(q_lv + r_lv)
    return se / (STEPS - 1), sur / (STEPS - 1)


GRID = [{"way": "moments", "k": k, "n0": n0, "hz": hz} for k in (1.5, 2, 3, 5, 10) for n0 in (1, 10, 100, 1000, 10000)
        for hz in (1 / 25, 1 / 50, 1 / 100, 1 / 200, 1 / 400, 1 / 800, 1 / 1600)]


def main():
    print("029b: learning the spell levels from her own life (tuned on seeds 0-9; scored on 10-39)\n")
    sc = [sum(run_learn(p, s)[0] for s in range(10)) / 10 for p in GRID]
    best = GRID[min(range(len(GRID)), key=lambda i: sc[i])]
    gf = min(P.GRID["filter"], key=lambda p: sum(P.run("filter", p, s)[0] for s in range(10)))
    gm = min(P.GRID["moods"], key=lambda p: sum(P.run("moods", p, s)[0] for s in range(10)))
    held = [run_learn(best, s) for s in range(10, 40)]
    filt = [P.run("filter", gf, s) for s in range(10, 40)]
    told = [P.run("moods", gm, s) for s in range(10, 40)]
    orac = [P.run("oracle", {}, s) for s in range(10, 40)]

    def cmp(a, b):
        d = [x[0] - y[0] for x, y in zip(a, b)]; dm = sum(d) / 30
        return f"{dm:+.4f} (se {math.sqrt(sum((v - dm) ** 2 for v in d) / 29 / 30):.4f})"
    print(f"{'worker':<40}{'squared error':>14}{'surprise':>10}{'vs fixed filter':>22}")
    for name, v in (("fixed filter (tuned)", filt), ("two feelings, told the levels", told),
                    ("two feelings, learning the levels", held), ("knows the truth (ceiling)", orac)):
        print(f"{name:<40}{sum(x[0] for x in v) / 30:14.4f}{sum(x[1] for x in v) / 30:10.3f}{'' if v is filt else cmp(v, filt):>22}")
    print(f"\nlearning vs told the levels: {cmp(held, told)}")
    print(f"settings: learning {best}; told {gm}; filter {gf}")
    tr = []
    run_learn(best, 10, tr)
    print(f"levels she ended with on seed 10: change {tr[0]:.3f} / {tr[1]:.3f} (true 0.01 / 1), fog {tr[2]:.3f} / {tr[3]:.3f} (true 0.25 / 4)")


if __name__ == "__main__":
    main()
