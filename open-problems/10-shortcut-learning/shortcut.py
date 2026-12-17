"""Open problem 10: shortcut learning.

Geirhos et al. (2020, arXiv:2004.07780): networks learn "decision rules that
perform well on standard benchmarks but fail to transfer". Here, on the real
UCI digits, every training image carries a mark (10 extra inputs, one lit) that
names the right digit 95% of the time and a wrong one 5% of the time, like a
background that usually goes with a class. At test time the mark is random, so
a network that leaned on it fails on images whose mark disagrees.

Score: worst-group accuracy (the lower of: mark agrees, mark disagrees) and
average accuracy, on test images with random marks.

Workers (none sees group labels while training, except Group DRO):
  erm        plain training
  jtt        Just Train Twice (Liu et al., ICML 2021): train briefly, then train
             again with the first model's mistakes upweighted
  family     Hadiya's diverse family alone: three nets, each seeing a random 70%
             of the inputs, vote
  hadiya     her family plus sleep: train briefly, then replay the moments her
             family got wrong or disagreed on, upweighted, and train again
  groupdro   Group DRO (Sagawa et al., ICLR 2020), which is told each training
             image's group: a reference that knows more than the others
Hyperparameters are tuned on worst-group accuracy of a validation set (random
marks), seeds 0-9; scored on held-out seeds 10-39.
Python 3, numpy, scikit-learn.
"""
import math
import sys
import numpy as np
from multiprocessing import Pool
from sklearn.datasets import load_digits

X0, Y0 = load_digits(return_X_y=True)
X0 = X0 / 16.0
D = 74
STEPS, LR, HID = 1500, 0.1, 64


def data(seed, rho=0.95):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(Y0))
    tr, va, te = idx[:1000], idx[1000:1300], idx[1300:]

    def mark(ix, agree_p):
        y = Y0[ix]
        agree = rng.random(len(ix)) < agree_p
        other = (y + rng.integers(1, 10, len(ix))) % 10
        m = np.where(agree, y, other)
        M = np.zeros((len(ix), 10)); M[np.arange(len(ix)), m] = 1.0
        return np.hstack([X0[ix], M]), y, agree
    return mark(tr, rho), mark(va, 0.5), mark(te, 0.5)


class Net:
    def __init__(self, rng, mask):
        self.mask = mask
        self.W1 = rng.normal(0, math.sqrt(2 / D), (D, HID)); self.b1 = np.zeros(HID)
        self.W2 = rng.normal(0, math.sqrt(2 / HID), (HID, 10)); self.b2 = np.zeros(10)

    def logits(self, X):
        return np.maximum(0, (X * self.mask) @ self.W1 + self.b1) @ self.W2 + self.b2

    def step(self, X, y, w, lr):
        V = X * self.mask
        h = np.maximum(0, V @ self.W1 + self.b1)
        z = h @ self.W2 + self.b2; z -= z.max(1, keepdims=True)
        p = np.exp(z); p /= p.sum(1, keepdims=True)
        d = p; d[np.arange(len(y)), y] -= 1; d *= (w / w.sum())[:, None]
        dh = (d @ self.W2.T) * (h > 0)
        self.W2 -= lr * h.T @ d; self.b2 -= lr * d.sum(0)
        self.W1 -= lr * V.T @ dh; self.b1 -= lr * dh.sum(0)


def fit(nets, X, y, w, steps, rng, groups=None, eta=0.0):
    q = np.ones(2) / 2
    for _ in range(steps):
        b = rng.integers(0, len(y), 64)
        wb = w[b].copy()
        if groups is not None:          # Group DRO: weight each group by its running loss
            for net in nets:
                z = net.logits(X[b]); z -= z.max(1, keepdims=True)
                lp = z - np.log(np.exp(z).sum(1, keepdims=True))
                loss = -lp[np.arange(len(b)), y[b]]
                for g in (0, 1):
                    s = groups[b] == g
                    if s.any():
                        q[g] *= math.exp(eta * loss[s].mean())
                q /= q.sum()
            cnt = np.array([(groups[b] == g).sum() for g in (0, 1)]) + 1e-9
            wb = wb * q[groups[b].astype(int)] / cnt[groups[b].astype(int)] * len(b)
        for net in nets:
            net.step(X[b], y[b], wb, LR)


def predict(nets, X):
    return sum(n.logits(X) for n in nets).argmax(1)


def make(rng, k, keep):
    if k == 1:
        return [Net(rng, np.ones(D))]
    return [Net(rng, (rng.random(D) < keep).astype(float)) for _ in range(k)]


def run(worker, p, seed, split="val", rho=0.95):
    (Xt, yt, at), (Xv, yv, av), (Xs, ys, as_) = data(seed, rho)
    X, y, agree = (Xv, yv, av) if split == "val" else (Xs, ys, as_)
    rng = np.random.default_rng(seed + 100)
    w = np.ones(len(yt))
    if worker == "erm":
        nets = make(rng, 1, 1); fit(nets, Xt, yt, w, STEPS, rng)
    elif worker == "family":
        nets = make(rng, 3, 0.7); fit(nets, Xt, yt, w, STEPS, rng)
    elif worker == "groupdro":
        nets = make(rng, 1, 1); fit(nets, Xt, yt, w, STEPS, rng, groups=at.astype(int), eta=p["eta"])
    else:
        k = 1 if worker == "jtt" else 3
        first = make(rng, k, 0.7); fit(first, Xt, yt, w, p["T1"], rng)
        preds = [n.logits(Xt).argmax(1) for n in first]
        if worker == "jtt":
            err = preds[0] != yt
        else:
            err = np.any([pr != yt for pr in preds], axis=0) | np.any([pr != preds[0] for pr in preds], axis=0)
        w = np.where(err, p["up"], 1.0)
        nets = make(rng, k, 0.7); fit(nets, Xt, yt, w, STEPS, rng)
    pr = predict(nets, X)
    acc_a = (pr[agree] == y[agree]).mean(); acc_d = (pr[~agree] == y[~agree]).mean()
    return min(acc_a, acc_d), (pr == y).mean(), acc_a, acc_d


GRID = {
    "erm": [{}], "family": [{}],
    "jtt": [{"T1": t, "up": u} for t in (25, 50, 150, 400, 1000, 1500) for u in (1.5, 2, 5, 20, 50, 100, 300, 1000)],
    "hadiya": [{"T1": t, "up": u} for t in (25, 50, 150, 400, 1000, 1500) for u in (1.5, 2, 5, 20, 50, 100, 300, 1000)],
    "groupdro": [{"eta": e} for e in (0.0003, 0.001, 0.003, 0.01, 0.1, 1.0)],
}
NAMES = {"erm": "plain training", "jtt": "Just Train Twice (Liu et al. 2021)", "family": "her diverse family alone",
         "hadiya": "Hadiya: family + sleep on her mistakes", "groupdro": "Group DRO (told the groups)"}


def main():
    for rho in (0.95, 0.99):
        one(rho)


def one(rho):
    print(f"Open problem 10: shortcut learning on real digits (mark agrees with the label {100*rho:.0f}% in training; random at test)")
    print("tuned on validation worst-group, seeds 0-9; scored on test, seeds 10-39\n")
    best = {}
    with Pool(4) as pool:
        for w, g in GRID.items():
            if len(g) == 1:
                best[w] = g[0]; continue
            out = pool.starmap(run, [(w, p, s, "val", rho) for p in g for s in range(10)])
            sc = [np.mean([o[0] for o in out[i*10:(i+1)*10]]) for i in range(len(g))]
            best[w] = g[int(np.argmax(sc))]
        held = {w: pool.starmap(run, [(w, best[w], s, "test", rho) for s in range(10, 40)]) for w in GRID}
    ref = np.array([h[0] for h in held["jtt"]])
    print(f"{'worker':<42}{'worst group':>12}{'average':>9}{'mark agrees':>13}{'disagrees':>11}   vs JTT (worst group)   settings")
    for w in GRID:
        a = np.array(held[w])
        d = a[:, 0] - ref
        cmp = "" if w == "jtt" else f"{d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(30):.3f})"
        print(f"{NAMES[w]:<42}{a[:,0].mean():12.3f}{a[:,1].mean():9.3f}{a[:,2].mean():13.3f}{a[:,3].mean():11.3f}   {cmp:<22} {best[w]}")
    print()


if __name__ == "__main__":
    main()
