"""Open problem 6: calibration when the world shifts.

Guo, Pleiss, Sun and Weinberger (ICML 2017, arXiv:1706.04599): "modern neural
networks, unlike those from a decade ago, are poorly calibrated". Their fix,
temperature scaling, is fitted once on clean held-out data, and calibration is
known to get worse when the inputs shift.

A being lives in a world that shifts, and she learns the outcome of many of
her guesses afterwards. Our answer is her remembered fallibility (open problem
4) made precise: she keeps, for each kind of moment (how odd the input looks
to her, and how sure her network is), a running record of how often she was
right, and says that as her confidence.

Data: the 1,797 real handwritten 8x8 digits that ship with scikit-learn
(larger sets could not be downloaded here). A small network (64-100-10) is
trained on clean digits. Then she lives a stream of 6,000 guesses on held-out
digits, in six spells of 1,000: clean; noisy; shifted one pixel; blurred;
noisy with faded contrast; clean again. After each guess she learns the
true label.
Workers (all give a confidence for their top guess):
  raw                 the network's own softmax confidence
  temperature         temperature scaling fitted once on clean validation
                      digits (Guo et al.)
  online temperature  temperature refitted every 50 guesses on recent outcomes
                      (window tuned; the standard answer, made to adapt)
  no oddness          Hadiya's rule without the oddness bands (an ablation:
                      online histogram binning by confidence only)
  Hadiya              confidence = her remembered accuracy for this kind of
                      moment: oddness (distance of the input from the nearest
                      digit average she learned, in 4 bands) x network
                      confidence (5 bands); each record a running average with
                      a half-life (tuned), starting from the raw confidence
Scores over the whole stream: expected calibration error (ECE, 15 bins; lower
is better), negative log-likelihood of the stated confidence being right
(NLL), and Brier score. Seeds 0-2 tune Hadiya's half-life; seeds 3-22 score.
Python 3 with numpy and scikit-learn:  python calibration.py > results.txt
"""
import math
import numpy as np
from sklearn.datasets import load_digits

X_ALL, Y_ALL = load_digits(return_X_y=True)
X_ALL = X_ALL / 16.0
SPELL, STEPS = 1000, 6000
KINDS = ["clean", "noise", "shift", "blur", "noise+fade", "clean again"]


def corrupt(x, kind, rng):
    img = x.reshape(8, 8).copy()
    if kind == "noise":
        img = img + rng.normal(0, 0.35, img.shape)
    elif kind == "shift":
        img = np.roll(img, 1, axis=1)
    elif kind == "blur":
        p = np.pad(img, 1, mode="edge")
        img = sum(p[i:i + 8, j:j + 8] for i in range(3) for j in range(3)) / 9
    elif kind == "noise+fade":
        img = 0.5 * img + rng.normal(0, 0.25, img.shape)
    return np.clip(img, 0, 1).reshape(64)


class Net:
    def __init__(self, rng):
        self.W1 = rng.normal(0, np.sqrt(2 / 64), (64, 100)); self.b1 = np.zeros(100)
        self.W2 = rng.normal(0, np.sqrt(2 / 100), (100, 10)); self.b2 = np.zeros(10)

    def logits(self, X):
        return np.maximum(0, X @ self.W1 + self.b1) @ self.W2 + self.b2

    def train(self, X, y, rng, steps=3000, lr=0.1):
        for _ in range(steps):
            b = rng.choice(len(y), 32)
            Xb, yb = X[b], y[b]
            h = np.maximum(0, Xb @ self.W1 + self.b1)
            z = h @ self.W2 + self.b2
            z -= z.max(1, keepdims=True)
            p = np.exp(z); p /= p.sum(1, keepdims=True)
            d = p; d[np.arange(len(yb)), yb] -= 1; d /= len(yb)
            dh = (d @ self.W2.T) * (h > 0)
            self.W2 -= lr * h.T @ d; self.b2 -= lr * d.sum(0)
            self.W1 -= lr * Xb.T @ dh; self.b1 -= lr * dh.sum(0)


def softmax(z, T=1.0):
    z = z / T
    z = z - z.max(-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(-1, keepdims=True)


def fit_T(Z, y):
    best, bT = 1e9, 1.0
    for T in np.exp(np.linspace(np.log(0.3), np.log(10), 60)):
        p = softmax(Z, T)[np.arange(len(y)), y]
        nll = -np.mean(np.log(p + 1e-12))
        if nll < best:
            best, bT = nll, T
    return bT


def setup(seed):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(X_ALL))
    tr, va, te = idx[:1000], idx[1000:1300], idx[1300:]
    net = Net(rng)
    net.train(X_ALL[tr], Y_ALL[tr], rng)
    means = np.array([X_ALL[tr][Y_ALL[tr] == c].mean(0) for c in range(10)])
    dtrain = np.min(np.linalg.norm(X_ALL[tr][:, None, :] - means[None], axis=2), axis=1)
    edges = np.quantile(dtrain, [0.5, 0.9, 0.99])  # bands of oddness, from her own learning
    T = fit_T(net.logits(X_ALL[va]), Y_ALL[va])
    stream = []
    for s, kind in enumerate(KINDS):
        for _ in range(SPELL):
            i = rng.choice(te)
            stream.append((corrupt(X_ALL[i], kind, rng), Y_ALL[i], s))
    Xs = np.array([a for a, _, _ in stream]); ys = np.array([b for _, b, _ in stream]); ss = np.array([c for _, _, c in stream])
    Z = net.logits(Xs)
    odd = np.min(np.linalg.norm(Xs[:, None, :] - means[None], axis=2), axis=1)
    oband = np.searchsorted(edges, odd)
    return Z, ys, ss, T, oband


def run(worker, seed, p, cache={}):
    if seed not in cache:
        cache[seed] = setup(seed)
    Z, ys, ss, T, oband = cache[seed]
    pred = Z.argmax(1)
    right = (pred == ys).astype(float)
    conf = np.zeros(len(ys))
    if worker == "raw":
        conf = softmax(Z).max(1)
    elif worker == "temp":
        conf = softmax(Z, T).max(1)
    elif worker == "online":
        Tc = T
        for t in range(len(ys)):
            if t >= 50 and t % 50 == 0:
                lo = max(0, t - p.get("win", 300))
                Tc = fit_T(Z[lo:t], ys[lo:t])
            conf[t] = softmax(Z[t], Tc).max()
    else:
        raw = softmax(Z).max(1)
        cband = np.minimum(4, (raw * 5).astype(int))
        k = 1 - 0.5 ** (1 / p["h"])
        rec = {}
        for t in range(len(ys)):
            key = (oband[t] if worker == "hadiya" else 0, cband[t])
            if key not in rec:
                rec[key] = raw[t]
            conf[t] = rec[key]
            rec[key] += k * (right[t] - rec[key])  # learn the outcome afterwards
    conf = np.clip(conf, 1e-4, 1 - 1e-4)
    return conf, right, ss


def scores(conf, right, mask=None):
    if mask is not None:
        conf, right = conf[mask], right[mask]
    bins = np.minimum(14, (conf * 15).astype(int))
    ece = sum(abs(right[bins == b].mean() - conf[bins == b].mean()) * (bins == b).mean() for b in range(15) if (bins == b).any())
    nll = -np.mean(right * np.log(conf) + (1 - right) * np.log(1 - conf))
    brier = np.mean((conf - right) ** 2)
    return ece, nll, brier


NAMES = {"raw": "raw network", "temp": "temperature scaling (Guo et al.)", "online": "online temperature (refit on outcomes)",
         "binning": "remembered accuracy, no oddness", "hadiya": "Hadiya (remembered accuracy by kind)"}


def main():
    print("Open problem 6: calibration when the world shifts (1,797 UCI digits; 6 spells of 1,000 guesses; seeds 3-22 scored)")
    conf, right, ss = run("raw", 3, {})
    print(f"sanity: seed 3 accuracy by spell: " + ", ".join(f"{k} {right[ss == i].mean():.2f}" for i, k in enumerate(KINDS)) + "\n")
    hs = [5, 10, 20, 50, 100, 200, 400]
    best = {}
    for w in ("hadiya", "binning"):
        tr = {h: np.mean([scores(*run(w, s, {"h": h})[:2])[0] for s in range(3)]) for h in hs}
        best[w] = {"h": min(tr, key=tr.get)}
        print(f"{w} half-life tuning (ECE, seeds 0-2):", {k: round(v, 4) for k, v in tr.items()}, "-> best", best[w]["h"])
    tr = {wn: np.mean([scores(*run("online", s, {"win": wn})[:2])[0] for s in range(3)]) for wn in (100, 200, 300, 600, 1000, 2000)}
    best["online"] = {"win": min(tr, key=tr.get)}
    print("online temperature window tuning (ECE, seeds 0-2):", {k: round(v, 4) for k, v in tr.items()}, "-> best", best["online"]["win"], "\n")
    res = {}
    for w in ("raw", "temp", "online", "binning", "hadiya"):
        res[w] = [run(w, s, best.get(w, {})) for s in range(3, 23)]
    sc = {w: np.array([scores(c, r) for c, r, _ in res[w]]) for w in res}
    print(f"{'worker':<40}{'ECE':>8}{'NLL':>8}{'Brier':>8}   ECE vs online temperature")
    for w in res:
        m = sc[w].mean(0)
        d = sc[w][:, 0] - sc["online"][:, 0]
        cmp = "" if w == "online" else f"{d.mean():+.4f} (se {d.std(ddof=1) / np.sqrt(len(d)):.4f})"
        print(f"{NAMES[w]:<40}{m[0]:8.4f}{m[1]:8.4f}{m[2]:8.4f}   {cmp}")
    print("\nECE by spell (mean over seeds 3-22):")
    print(f"{'worker':<40}" + "".join(f"{k:>13}" for k in KINDS))
    for w in res:
        row = [np.mean([scores(c, r, ss == i)[0] for c, r, ss in res[w]]) for i in range(len(KINDS))]
        print(f"{NAMES[w]:<40}" + "".join(f"{v:13.4f}" for v in row))


if __name__ == "__main__":
    main()
