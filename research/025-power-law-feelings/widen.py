"""025c: nu and k ended at the edge of their grids in joint_check.py. This searches
beyond them (nu up to 8, k down to 0.0075, t0 up to 320) on seeds 0-9 and scores
the best on seeds 10-39.  python widen.py > results_widen.txt
"""
import itertools, sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import power_law as m
SETS = {False: {"base": 0.15, "T": 50, "a": 0.5}, True: {"base": 0.15, "T": 10, "a": 0.25}}
for many, label in ((False, "one timescale"), (True, "many timescales")):
    best = None
    for t0, nu, k, base in itertools.product((20, 80, 320), (2, 4, 8), (0.0075, 0.015, 0.03), (0.1, 0.15, 0.2)):
        p = dict(SETS[many], t0=t0, nu=nu, k=k, base=base)
        c = m.score("power-law feeling", p, range(10), many)
        if best is None or c < best[0]:
            best = (c, p)
    print(label, round(best[0]), best[1], round(m.score("power-law feeling", best[1], range(10, 40), many)), flush=True)
