"""Tuning-edge check: her memory-of-moments settings hit the edge of the grid at 2% and 4%.
Widen gamma and H0 and score again (tune on seeds 0-9, held out 10-39), against suspicion alone."""
import numpy as np, math
from multiprocessing import Pool
import sdc
G = [{"k": 2, "gamma": g, "H0": H} for g in (2, 3, 5, 8) for H in (1e7, 1e8, 1e9, 1e10)]
if __name__ == "__main__":
    with Pool(4) as pool:
        for b in (0.02, 0.04):
            out = pool.starmap(sdc.run, [("hadiya", p, s, b) for p in G for s in range(10)])
            sc = [np.mean([o[0] for o in out[i*10:(i+1)*10]]) for i in range(len(G))]
            best = G[int(np.argmin(sc))]
            h = np.array([o[0] for o in pool.starmap(sdc.run, [("hadiya", best, s, b) for s in range(10, 40)])])
            r = np.array([o[0] for o in pool.starmap(sdc.run, [("suspect", {"k": 2}, s, b) for s in range(10, 40)])])
            lr = np.log((h + 1) / (r + 1))
            print(f"budget {100*b:.0f}%: best {best}; harm {h.mean():.0f} vs suspicion only {r.mean():.0f}: "
                  f"x{math.exp(lr.mean()):.3f} (se {lr.std(ddof=1)/math.sqrt(30):.3f})")
