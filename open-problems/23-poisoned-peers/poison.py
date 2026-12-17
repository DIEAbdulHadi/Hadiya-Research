"""Open problem 23: learning together when some peers lie (Byzantine-robust federated learning), real digits.

20 peers each hold a shard of the UCI digits, skewed toward 3 of the 10 digits (not identically
distributed). Each round every peer sends a gradient of a shared softmax classifier on a batch of its
data; the gradients are combined and the model takes a step. 6 peers (30%) are attackers:
  signflip  send the honest mean's direction reversed and scaled up
  alie      "a little is enough" (Baruch et al. 2019): mean minus z standard deviations, built to slip
            past median, trimmed mean and Krum
  labelflip train on digits with wrong labels (d -> 9 - d)
  sleeper   honest for the first 150 rounds, then alie
Combiners:
  mean        plain averaging (FedAvg)
  median      coordinate-wise median (Yin et al. 2018)
  trimmed     coordinate-wise trimmed mean, dropping the top and bottom 30%
  krum        multi-Krum: average the peers whose updates sit closest to others (Blanchard et al. 2017)
  cclip       centered clipping around the last step (Karimireddy, He and Jaggi 2021)
  fltrust     trust each peer by the cosine of its update with one made on a small clean set the
              combiner holds (100 digits), rescaled to that update's size (Cao et al., NDSS 2021)
  hadiya      the same small set is her own lived moments, but trust is remembered: each peer's trust is
              its agreement with her lived update, averaged over the rounds they have lived together
              (fading with a half-life), and a peer's trust falls at once and stays low after a round
              in which it points against her (distrust is slow to forgive)
Scored by accuracy on 600 held-out digits after 300 rounds. Settings tuned on seeds 0-9, scored on 10-39.
"""
import sys, math
import numpy as np
from multiprocessing import Pool
from sklearn.datasets import load_digits
X_ALL, Y_ALL = load_digits(return_X_y=True); X_ALL = X_ALL / 16.0
NP, NB, ROUNDS, LR, BATCH = 20, 6, 300, 0.5, 32

def grad(W, X, Y):
    Z = X @ W; Z -= Z.max(1, keepdims=True); P = np.exp(Z); P /= P.sum(1, keepdims=True)
    P[np.arange(len(Y)), Y] -= 1; return X.T @ P / len(Y)

def setup(seed):
    rng = np.random.default_rng(seed); perm = rng.permutation(len(X_ALL))
    test, root, rest = perm[:600], perm[600:700], perm[700:]
    shards = [[] for _ in range(NP)]
    favs = [rng.choice(10, 3, replace=False) for _ in range(NP)]
    for i in rest:
        y = Y_ALL[i]; cand = [p for p in range(NP) if y in favs[p]]
        p = rng.choice(cand) if cand and rng.random() < 0.8 else rng.integers(NP); shards[p].append(i)
    bad = rng.choice(NP, NB, replace=False)
    return rng, test, root, [np.array(s) for s in shards], set(bad.tolist())

def run(method, attack, p, seed):
    rng, test, root, shards, bad = setup(seed)
    Xb = np.c_[X_ALL, np.ones(len(X_ALL))]
    W = np.zeros((65, 10)); prev = np.zeros_like(W)
    trust = np.zeros(NP); lived = np.zeros(NP); scar = np.zeros(NP)
    dec = 2 ** (-1 / p.get('h', 20))
    for r in range(ROUNDS):
        G = []
        for i in range(NP):
            idx = rng.choice(shards[i], BATCH)
            y = Y_ALL[idx].copy()
            if i in bad and attack == 'labelflip': y = 9 - y
            G.append(grad(W, Xb[idx], y).ravel())
        G = np.array(G); honest = [i for i in range(NP) if i not in bad]
        active = attack in ('signflip', 'alie') or (attack == 'sleeper' and r >= 150)
        if active:
            mu = G[honest].mean(0); sd = G[honest].std(0)
            fake = -4.0 * mu if attack == 'signflip' else mu - 1.0 * sd
            for i in bad: G[i] = fake
        if method == 'mean': g = G.mean(0)
        elif method == 'median': g = np.median(G, 0)
        elif method == 'trimmed':
            k = int(0.3 * NP); g = np.sort(G, 0)[k:NP - k].mean(0)
        elif method == 'krum':
            D = ((G[:, None, :] - G[None, :, :]) ** 2).sum(-1); f = NB
            sc = np.sort(D, 1)[:, 1:NP - f - 1].sum(1); g = G[np.argsort(sc)[:NP - f]].mean(0)
        elif method == 'cclip':
            v = prev.ravel().copy()
            for _ in range(3):
                d = G - v; nrm = np.linalg.norm(d, axis=1, keepdims=True); v = v + (d * np.minimum(1, p['tau'] / (nrm + 1e-12))).mean(0)
            g = v
        elif method in ('fltrust', 'hadiya'):
            ridx = rng.choice(root, BATCH); g0 = grad(W, Xb[ridx], Y_ALL[ridx]).ravel(); n0 = np.linalg.norm(g0) + 1e-12
            cos = G @ g0 / (np.linalg.norm(G, axis=1) + 1e-12) / n0
            if method == 'fltrust': ts = np.maximum(cos, 0)
            else:
                trust = trust * dec + cos * (1 - dec); lived += 1
                scar = np.maximum(scar * p['forgive'], (cos < 0).astype(float))
                ts = np.maximum(trust, 0) * (1 - 2 ** (-lived / p['h'])) * (1 - scar)
            if ts.sum() < 1e-9: g = g0
            else:
                scaled = G / (np.linalg.norm(G, axis=1, keepdims=True) + 1e-12) * n0
                g = (ts[:, None] * scaled).sum(0) / ts.sum()
        W = W - LR * g.reshape(W.shape); prev = g.reshape(W.shape)
        if not np.isfinite(W).all(): return 0.0
    return float((np.argmax(Xb[test] @ W, 1) == Y_ALL[test]).mean())

ATTACKS = ['none', 'signflip', 'alie', 'labelflip', 'sleeper']
GRIDS = {'mean': [{}], 'median': [{}], 'trimmed': [{}], 'krum': [{}],
         'cclip': [dict(tau=t) for t in (0.1, 0.3, 1.0, 3.0)],
         'fltrust': [{}],
         'hadiya': [dict(h=h, forgive=f) for h in (5, 20, 80) for f in (0.0, 0.9, 0.99)]}
def job(a): m, i, at, sd = a; return m, i, at, sd, run(m, at, GRIDS[m][i], sd)

if __name__ == '__main__':
    with Pool(4) as pool:
        res = pool.map(job, [(m, i, at, sd) for m, g in GRIDS.items() for i in range(len(g)) for at in ATTACKS for sd in range(40)])
    R = {}
    for m, i, at, sd, a in res: R[(m, i, at, sd)] = a
    print("23: learning together with 6 lying peers out of 20 (accuracy on 600 held-out real digits after 300 rounds)")
    print("tuned on seeds 0-9 (mean over all attacks), scored on seeds 10-39\n")
    print(f"{'combiner':9s}" + ''.join(f"{a:>11s}" for a in ATTACKS) + f"{'worst':>8s}   settings")
    best = {}
    for m, g in GRIDS.items():
        best[m] = max(range(len(g)), key=lambda i: np.mean([R[(m, i, at, sd)] for at in ATTACKS for sd in range(10)]))
        v = [np.mean([R[(m, best[m], at, sd)] for sd in range(10, 40)]) for at in ATTACKS]
        print(f"{m:9s}" + ''.join(f"{x:11.3f}" for x in v) + f"{min(v):8.3f}   {g[best[m]]}")
    print()
    for at in ATTACKS:
        h = np.array([R[('hadiya', best['hadiya'], at, sd)] for sd in range(10, 40)])
        f = np.array([R[('fltrust', 0, at, sd)] for sd in range(10, 40)]); d = h - f
        print(f"  {at:10s} hadiya - fltrust {d.mean():+.4f} (se {d.std(ddof=1)/math.sqrt(len(d)):.4f})")
