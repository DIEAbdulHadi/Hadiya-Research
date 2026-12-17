"""Her settings ended at an edge with the server that drops abandoned requests; widen them there."""
import numpy as np, math
from multiprocessing import Pool
import metastable as m
grid = [dict(h=h, theta=th, rel=rl, jit=1, shed_at=sa, shed_k=8) for h in (0.25, 0.5) for th in (0.3, 0.6, 1.1)
        for rl in (5, 20) for sa in (0.5, 0.8, 1.1)]
def sc(i): return i, np.mean([m.run('hadiya', grid[i], s, sd, 'drop')[0] for s in m.SCEN for sd in range(10)])
def ev(a): p, s, sd = a; return s, sd, m.run(*p, s, sd, 'drop')[0]
if __name__ == '__main__':
    with Pool(4) as pool:
        best = max(pool.map(sc, range(len(grid))), key=lambda x: x[1])[0]
        print("server drop, her widened settings:", grid[best])
        for name, p in [('hadiya', ('hadiya', grid[best])), ('backoff', ('backoff', dict(base=32, cap=256)))]:
            r = pool.map(ev, [(p, s, sd) for s in m.SCEN for sd in range(10, 40)])
            print(f"  {name:8s}", '  '.join(f"{s}: {np.mean([x[2] for x in r if x[0]==s]):.3f}" for s in m.SCEN))
