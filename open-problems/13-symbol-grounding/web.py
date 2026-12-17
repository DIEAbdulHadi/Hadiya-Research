"""13b: her family learns from the web of her moments.

First a name spreads through the web of how all her lived moments resemble
one another (label spreading); then her diverse family learns from the told
moments plus the spread names it is sure of, keeping only those where the
spread name is clear (above a tuned share tau); then she names new images by
her family's vote, or by the vote averaged with the web's own answer (mix).
Tuned on seeds 0-9 (tuning images), scored on test images, seeds 10-39,
against label spreading alone.
"""
import math
import sys
import numpy as np
from multiprocessing import Pool
from sklearn.semi_supervised import LabelSpreading
import grounding as G
A = G.A


def run_web(p, seed, k, on="tune"):
    told, untold, tune, test = G.split(seed, k)
    X, Y = A.X_ALL, A.Y_ALL
    ev = tune if on == "tune" else test
    Xa = np.vstack([X[told], X[untold]]); ya = np.concatenate([Y[told], -np.ones(len(untold), int)])
    ls = LabelSpreading(kernel="knn", n_neighbors=p["nn"], alpha=p["alpha"], max_iter=200).fit(Xa, ya)
    dist = np.nan_to_num(ls.label_distributions_[len(told):])
    keep = dist.max(1) >= p["tau"]
    Xl = np.vstack([X[told], X[untold][keep]]); yl = np.concatenate([Y[told], dist.argmax(1)[keep]])
    fam = A.build("family", np.random.default_rng(seed + 5))
    A.train(fam, Xl, yl, np.random.default_rng(seed + 6), steps=1500)
    pf = sum(G.softmax(m.logits(X[ev])) for m in fam) / 3
    pw = np.nan_to_num(ls.predict_proba(X[ev]))
    pred = ((1 - p["mix"]) * pf + p["mix"] * pw).argmax(1)
    return float((pred == Y[ev]).mean())


GRID = [{"nn": n, "alpha": a, "tau": t, "mix": m} for n in (7, 15, 25) for a in (0.5, 0.8, 0.95)
        for t in (0.0, 0.5, 0.8) for m in (0.0, 0.5)]
LS = {1: {"nn": 15, "alpha": 0.95}, 2: {"nn": 15, "alpha": 0.5}, 5: {"nn": 7, "alpha": 0.8}}


def main():
    print("13b: her family learns from the web of her moments (tuned on seeds 0-9; scored on test, seeds 10-39)\n")
    with Pool(4) as pool:
        for k in (1, 2, 5):
            out = pool.starmap(run_web, [(p, s, k, "tune") for p in GRID for s in range(10)])
            sc = [np.mean(out[i*10:(i+1)*10]) for i in range(len(GRID))]
            best = GRID[int(np.argmax(sc))]
            h = np.array(pool.starmap(run_web, [(best, s, k, "test") for s in range(10, 40)]))
            r = np.array(pool.starmap(G.run, [("propagation", LS[k], s, k, "test") for s in range(10, 40)]))
            d = h - r
            print(f"told {k} per word: web + family {h.mean():.3f}; label spreading {r.mean():.3f}; "
                  f"difference {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(30):.3f})   {best}", flush=True)


if __name__ == "__main__":
    main()
