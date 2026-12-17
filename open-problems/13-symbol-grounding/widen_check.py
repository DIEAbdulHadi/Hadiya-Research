"""Tuning-edge check: self-training and Hadiya chose settings at the edge of their grid.
Widen nights, share and margin; tune on seeds 0-9, score on 10-39, told 1 and 5 moments per word."""
import math
import numpy as np
from multiprocessing import Pool
import grounding as G

W = [{"nights": n, "margin": m, "share": s} for n in (6, 10) for m in (0.15, 0.3, 0.6) for s in (0.6, 0.9)]
if __name__ == "__main__":
    with Pool(4) as pool:
        for k in (1, 5):
            ref = np.array(pool.starmap(G.run, [("propagation", {"nn": 15 if k == 1 else 7, "alpha": 0.95 if k == 1 else 0.8}, s, k, "test") for s in range(10, 40)]))
            for w in ("selftrain", "hadiya"):
                out = pool.starmap(G.run, [(w, p, s, k, "tune") for p in W for s in range(10)])
                sc = [np.mean(out[i*10:(i+1)*10]) for i in range(len(W))]
                best = W[int(np.argmax(sc))]
                h = np.array(pool.starmap(G.run, [(w, best, s, k, "test") for s in range(10, 40)]))
                d = h - ref
                print(f"told {k}: {w:<10} {h.mean():.3f} vs label spreading {ref.mean():.3f}: {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(30):.3f})  {best}", flush=True)
