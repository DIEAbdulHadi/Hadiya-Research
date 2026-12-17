"""28b: does feeling surprise help her let go when the world changes? Tuned on seeds 0-4; scored on fresh
seeds 20-34, never used before, against W-TinyLFU and her first version."""
import numpy as np, math
from multiprocessing import Pool
import cache as C
G = C.GRIDS2['hadiya2']
def job(a):
    pol, p, k, f, sd = a; cap = int(C.NK * f); tr = C.loop_trace(sd, cap) if k == 'loop' else C.trace(k, sd)
    return pol, str(p), k, f, sd, C.sim(pol, cap, tr, p)
if __name__ == '__main__':
    cols = [(k, f) for k in C.KINDS for f in (0.01, 0.05)]
    with Pool(4) as pool:
        R = {(a, b, k, f, sd): v for a, b, k, f, sd, v in pool.map(job, [('hadiya2', p, k, f, sd) for p in G for k, f in cols for sd in range(5)], chunksize=4)}
        b = max(G, key=lambda p: np.mean([R[('hadiya2', str(p), k, f, sd)] for k, f in cols for sd in range(5)]))
        H1 = dict(H=100000, adm=1.0)
        F = {(a, bb, k, f, sd): v for a, bb, k, f, sd, v in pool.map(job, [(pol, p, k, f, sd) for pol, p in (('hadiya2', b), ('hadiya', H1), ('wtinylfu', {})) for k, f in cols for sd in range(20, 35)], chunksize=4)}
    print("28b: surprise makes her let go faster. Best setting on seeds 0-4:", b)
    print("fresh seeds 20-34, hit ratio:\n")
    print(f"{'policy':9s}" + ''.join(f"{k+' '+str(int(f*100))+'%':>12s}" for k, f in cols) + f"{'mean':>8s}")
    for pol, p in (('wtinylfu', {}), ('hadiya', H1), ('hadiya2', b)):
        v = [np.mean([F[(pol, str(p), k, f, sd)] for sd in range(20, 35)]) for k, f in cols]
        print(f"{pol:9s}" + ''.join(f"{x:12.3f}" for x in v) + f"{np.mean(v):8.3f}")
    for k, f in cols:
        d = np.array([F[('hadiya2', str(b), k, f, sd)] - F[('wtinylfu', '{}', k, f, sd)] for sd in range(20, 35)])
        print(f"  {k} {int(f*100)}%: hadiya2 - wtinylfu {d.mean():+.4f} (se {d.std(ddof=1)/math.sqrt(len(d)):.4f})")
