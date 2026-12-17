"""Her half-life ended at the bottom of its range (5 rounds); widen it and compare with FLTrust again."""
import numpy as np, math
from multiprocessing import Pool
import poison as P
grid = [dict(h=h, forgive=f) for h in (1, 2, 5) for f in (0.5, 0.9, 0.99)]
def job(a): i, at, sd = a; return i, at, sd, P.run('hadiya', at, grid[i], sd)
def fj(a): at, sd = a; return at, sd, P.run('fltrust', at, {}, sd)
if __name__ == '__main__':
    with Pool(4) as pool:
        res = pool.map(job, [(i, at, sd) for i in range(len(grid)) for at in P.ATTACKS for sd in range(40)])
        fl = {(at, sd): a for at, sd, a in pool.map(fj, [(at, sd) for at in P.ATTACKS for sd in range(10, 40)])}
    R = {(i, at, sd): a for i, at, sd, a in res}
    b = max(range(len(grid)), key=lambda i: np.mean([R[(i, at, sd)] for at in P.ATTACKS for sd in range(10)]))
    print("23, her settings widened; best on seeds 0-9:", grid[b])
    for at in P.ATTACKS:
        h = np.array([R[(b, at, sd)] for sd in range(10, 40)]); d = h - np.array([fl[(at, sd)] for sd in range(10, 40)])
        print(f"  {at:10s} hadiya {h.mean():.3f}   hadiya - fltrust {d.mean():+.4f} (se {d.std(ddof=1)/math.sqrt(len(d)):.4f})")
