"""Two rivals still had settings at an edge (sliding-window UCB's exploration 0.1; the per-arm reset's window 60
and level 0.35). Widen them and compare with hers again on seeds 10-39."""
import numpy as np, math
from multiprocessing import Pool
import bandits as B
G = {'swucb': [dict(W=W, c=c) for W in (1000, 2000) for c in (0.02, 0.05, 0.1)],
     'cducb': [dict(w=w, z=z) for w in (60, 120, 240) for z in (0.35, 0.45, 0.55)]}
H = dict(h=3000, w=30, z=0.25)
def job(a): pol, i, k, sd = a; p = H if pol == 'hadiya' else G[pol][i]; return pol, i, k, sd, B.run(pol, p, k, sd)
if __name__ == '__main__':
    jobs = [(pol, i, k, sd) for pol, g in G.items() for i in range(len(g)) for k in B.KINDS for sd in range(40)]
    jobs += [('hadiya', 0, k, sd) for k in B.KINDS for sd in range(10, 40)]
    with Pool(4) as pool: R = {(pol, i, k, sd): v for pol, i, k, sd, v in pool.map(job, jobs, chunksize=2)}
    for pol, g in G.items():
        b = min(range(len(g)), key=lambda i: np.mean([R[(pol, i, k, sd)] for k in B.KINDS for sd in range(10)]))
        v = [np.mean([R[(pol, b, k, sd)] for sd in range(10, 40)]) for k in B.KINDS]
        print(f"{pol:6s} widened, best {g[b]}: " + "  ".join(f"{k} {x:.0f}" for k, x in zip(B.KINDS, v)) + f"  mean {np.mean(v):.0f}")
        d = np.array([np.mean([R[('hadiya', 0, k, sd)] for k in B.KINDS]) - np.mean([R[(pol, b, k, sd)] for k in B.KINDS]) for sd in range(10, 40)])
        print(f"   hadiya - {pol} (mean of the four worlds): {d.mean():+.0f} (se {d.std(ddof=1)/math.sqrt(len(d)):.0f})")
