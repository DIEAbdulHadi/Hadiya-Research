"""Her settings ended at edges (half-life 80, hedge level 1.5, wait 4); widen them and compare with least2 again."""
import numpy as np, math
from multiprocessing import Pool
import tail as T
grid = [dict(h=h, k=k, m=m) for h in (80, 320, 1280) for k in (1.2, 1.5) for m in (4, 8)]
def job(a): i, sd = a; return i, sd, T.run('hadiya', grid[i], sd)
def lj(sd): return sd, T.run('least2', {}, sd)
if __name__ == '__main__':
    with Pool(4) as pool:
        R = {(i, sd): r for i, sd, r in pool.map(job, [(i, sd) for i in range(len(grid)) for sd in range(40)])}
        L = dict(pool.map(lj, range(10, 40)))
    b = min(range(len(grid)), key=lambda i: np.mean([R[(i, sd)][1] for sd in range(10)]))
    v = np.array([R[(b, sd)] for sd in range(10, 40)])
    print("26, her settings widened; best on seeds 0-9:", grid[b])
    print(f"  hadiya  p99 {v[:,0].mean():.2f}  p99.9 {v[:,1].mean():.2f}  mean {v[:,2].mean():.2f}  extra {v[:,3].mean()*100:.1f}%")
    for k, lab in ((0, 'p99'), (1, 'p99.9')):
        d = v[:, k] - np.array([L[sd][k] for sd in range(10, 40)])
        print(f"  hadiya - least2 {lab}: {d.mean():+.2f} ms (se {d.std(ddof=1)/math.sqrt(len(d)):.2f})")
