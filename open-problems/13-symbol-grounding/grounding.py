"""Open problem 13: symbol grounding, with almost no teaching.

Harnad (1990, Physica D 42: 335-346) asked how the meanings of symbols can be
grounded in something other than more symbols: "How can the semantic
interpretation of a formal symbol system be made intrinsic to the system?"
His answer was sensory categories. The practical question for a being is how
few lived moments of "this is called w3" she needs, when she also lives many
moments she is never told about.

Real data: the 1,797 UCI handwritten digits. Ten words, one per digit. She
lives 1,000 moments (images). For only k of them per word (k = 1, 2 or 5) is
she told the word. 300 moments are kept aside to tune on, the rest to test.

Workers
  nearest       name a new image by the nearest told moment
  propagation   label spreading over a graph of all her moments (Zhou et al.
                2004; scikit-learn LabelSpreading), a strong known answer
  selftrain     one network; each night it adds the untold moments it is most
                sure of, with its own names, and retrains (self-training)
  hadiya        her diverse family; each night she adds only the untold moments
                where every member agrees and the vote is clear, and retrains
                (in the manner of tri-training, Zhou and Li 2005)
Tuned on the tuning moments, seeds 0-9; scored on test images, seeds 10-39.
Python 3, numpy, scikit-learn.
"""
import math
import sys
import numpy as np
from multiprocessing import Pool
from sklearn.semi_supervised import LabelSpreading
sys.path.insert(0, "../07-adversarial-examples")
import adversarial as A


def split(seed, k):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(A.Y_ALL))
    life, tune, test = idx[:1000], idx[1000:1300], idx[1300:]
    told = np.concatenate([rng.choice(life[A.Y_ALL[life] == d], k, replace=False) for d in range(10)])
    untold = np.setdiff1d(life, told)
    return told, untold, tune, test


def softmax(z):
    z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)


def run(worker, p, seed, k, on="tune"):
    told, untold, tune, test = split(seed, k)
    X, Y = A.X_ALL, A.Y_ALL
    ev = tune if on == "tune" else test
    if worker == "nearest":
        d = ((X[ev][:, None, :] - X[told][None, :, :]) ** 2).sum(-1)
        return float((Y[told][d.argmin(1)] == Y[ev]).mean())
    if worker == "propagation":
        Xa = np.vstack([X[told], X[untold]]); ya = np.concatenate([Y[told], -np.ones(len(untold), int)])
        m = LabelSpreading(kernel="knn", n_neighbors=p["nn"], alpha=p["alpha"], max_iter=200).fit(Xa, ya)
        return float((m.predict(X[ev]) == Y[ev]).mean())
    rng = np.random.default_rng(seed + 9)
    members = A.build("standard" if worker == "selftrain" else "family", np.random.default_rng(seed + 5))
    Xl, yl = X[told], Y[told]
    pool = untold.copy()
    for night in range(p["nights"] + 1):
        for m in members:
            m.__init__(np.random.default_rng(seed + 50 + night), hidden=m.W1.shape[1], quant=m.quant)
        A.train(members, Xl, yl, np.random.default_rng(seed + 60 + night), steps=800)
        if night == p["nights"] or len(pool) == 0:
            break
        probs = [softmax(m.logits(X[pool])) for m in members]
        tot = sum(probs) / len(probs); lab = tot.argmax(1)
        srt = np.sort(tot, 1); margin = srt[:, -1] - srt[:, -2]
        if worker == "hadiya":
            ok = np.all([q.argmax(1) == lab for q in probs], axis=0) & (margin >= p["margin"])
        else:
            ok = margin >= p["margin"]
        take = np.where(ok)[0]
        take = take[np.argsort(-margin[take])][: int(p["share"] * len(pool))]
        Xl = np.vstack([Xl, X[pool[take]]]); yl = np.concatenate([yl, lab[take]])
        pool = np.delete(pool, take)
    pred = sum(m.logits(X[ev]) for m in members).argmax(1)
    return float((pred == Y[ev]).mean())


GRID = {
    "nearest": [{}],
    "propagation": [{"nn": n, "alpha": a} for n in (3, 5, 7, 10, 15, 25) for a in (0.05, 0.2, 0.5, 0.8, 0.95, 0.99)],
    "selftrain": [{"nights": n, "margin": m, "share": s} for n in (1, 3, 6) for m in (0.3, 0.6, 0.9) for s in (0.1, 0.3, 0.6)],
    "hadiya": [{"nights": n, "margin": m, "share": s} for n in (1, 3, 6) for m in (0.3, 0.6, 0.9) for s in (0.1, 0.3, 0.6)],
}
NAMES = {"nearest": "nearest told moment", "propagation": "label spreading (Zhou et al. 2004)",
         "selftrain": "self-training, one network", "hadiya": "Hadiya: family, adds only what all agree on"}


def main():
    print("Open problem 13: symbol grounding with almost no teaching (real digits; tuned on seeds 0-9, scored on test, seeds 10-39)")
    for k in (1, 2, 5):
        best = {}
        with Pool(4) as pool:
            for w, g in GRID.items():
                out = pool.starmap(run, [(w, p, s, k, "tune") for p in g for s in range(10)])
                sc = [np.mean(out[i*10:(i+1)*10]) for i in range(len(g))]
                best[w] = g[int(np.argmax(sc))]
            held = {w: np.array(pool.starmap(run, [(w, best[w], s, k, "test") for s in range(10, 40)])) for w in GRID}
        print(f"\ntold {k} moment(s) per word ({10*k} in all, out of 1,000 lived)")
        for w in GRID:
            d = held[w] - held["propagation"]
            cmp = "" if w == "propagation" else f"{d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(30):.3f})"
            print(f"  {NAMES[w]:<46}{held[w].mean():.3f}   {cmp:<20}{best[w]}")


if __name__ == "__main__":
    main()
