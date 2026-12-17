"""Her memory setting ended at the top of its range (H = 100,000 requests); widen it."""
import numpy as np, math
from multiprocessing import Pool
import cache as C
grid = [dict(H=H, adm=1.0) for H in (100000, 400000, 1600000)]
def job(a):
    i, k, f, sd = a; cap = int(C.NK * f); tr = C.loop_trace(sd, cap) if k == 'loop' else C.trace(k, sd)
    return i, k, f, sd, C.sim('hadiya', cap, tr, grid[i])
if __name__ == '__main__':
    with Pool(4) as pool: res = pool.map(job, [(i, k, f, sd) for i in range(3) for k in C.KINDS for f in (0.01, 0.05) for sd in range(20)], chunksize=4)
    R = {(i, k, f, sd): v for i, k, f, sd, v in res}
    b = max(range(3), key=lambda i: np.mean([R[(i, k, f, sd)] for k in C.KINDS for f in (0.01, 0.05) for sd in range(5)]))
    print("28, her memory widened; best on seeds 0-4:", grid[b])
    print("  " + "  ".join(f"{k} {int(f*100)}%: {np.mean([R[(b, k, f, sd)] for sd in range(5, 20)]):.3f}" for k in C.KINDS for f in (0.01, 0.05)))
    print(f"  mean over all traces and sizes: {np.mean([R[(b, k, f, sd)] for k in C.KINDS for f in (0.01, 0.05) for sd in range(5, 20)]):.3f}")
