"""009c: the tuning check (rule added after research 025). immune.py searched the
fever's half-life and k jointly, but the best half-life (0.25 days) was the
lowest value in the grid. Here the grid is widened downwards and the best is
scored on the same held-out worlds 10-39.
Python 3, standard library only:  python tuning_check.py > results_tuning_check.txt
"""
import immune as m

for policy in ("danger + fever", "full"):
    best = None
    for hl in (0.03, 0.06, 0.125, 0.25, 0.5, 1, 2):
        for k in (0.025, 0.05, 0.1, 0.25, 0.5, 1, 2, 4):
            c = sum(m.run(policy, s, hl, k)[0] for s in range(10))
            if best is None or c < best[0]:
                best = (c, hl, k)
    old = m.tune(policy)
    res_new = [m.run(policy, s, best[1], best[2]) for s in range(10, 40)]
    res_old = [m.run(policy, s, *old) for s in range(10, 40)]
    f = lambda rows, i: sum(r[i] for r in rows) / 30
    print(f"{policy:<15} first grid: half-life {old[0]} d, k {old[1]}: cost {f(res_old, 0):.0f}, attacks through {100 * f(res_old, 1):.1f}%, honest refused {100 * f(res_old, 2):.1f}%")
    print(f"{'':<15} widened:    half-life {best[1]} d, k {best[2]}: cost {f(res_new, 0):.0f}, attacks through {100 * f(res_new, 1):.1f}%, honest refused {100 * f(res_new, 2):.1f}%")
