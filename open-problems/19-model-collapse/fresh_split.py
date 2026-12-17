"""A fresh test of the after-the-fact split from collapse.py: learn labels from everything (accumulate),
make things only from lived moments. Run on new seeds 40-69, never used before."""
import numpy as np, math
from multiprocessing import Pool
import collapse as c
def job(sd): return c.run(sd, None)
if __name__ == '__main__':
    with Pool(4) as pool: res = pool.map(job, range(40, 70))
    acc = np.array([r['accumulate'][0] for r in res]); det = np.array([r['detector@0.7'][0] for r in res])
    print("Fresh seeds 40-69 (30 runs). The split takes its classifier from accumulate and its generator from lived only.\n")
    print(f"{'learner':22s} {'accuracy':>9s} {'tstr':>7s} {'spread':>7s}")
    for lab, a, g in [('accumulate', 'accumulate', 'accumulate'), ('detector', 'detector@0.7', 'detector@0.7'),
                      ('lived only', 'lived', 'lived'), ('split (hers, post hoc)', 'accumulate', 'lived')]:
        print(f"{lab:22s} {np.mean([r[a][0] for r in res]):9.3f} {np.mean([r[g][1] for r in res]):7.3f} {np.mean([r[g][2] for r in res]):7.2f}")
    d = np.array([r['detector@0.7'][1] - r['lived'][1] for r in res])
    print(f"\ndetector tstr - split tstr: {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(len(d)):.3f})")
    d = np.array([r['lived'][2] - r['detector@0.7'][2] for r in res])
    print(f"split spread - detector spread: {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(len(d)):.3f})")
