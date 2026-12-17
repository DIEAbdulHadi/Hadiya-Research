"""Open problem 19: model collapse, learning from a world that fills up with models' own output.

Real digits (UCI, 8x8). Each generation a learner gets a few new real moments it lived itself (30) and
a large batch from the web (300). The web's share made by models grows each generation (30% -> 90%),
and that output comes from the public chain of models that train on the web as it is (Shumailov et al.
2024). Nobody is told which web items were made by a model.

Each learner keeps a training set, fits a generator (one Gaussian per digit, shrunk covariance) and a
classifier (logistic regression). Scored on a held-out set of real digits after 12 generations:
  accuracy    of its classifier on real digits
  tstr        accuracy on real digits of a classifier trained only on 2,000 samples of its generator
  spread      its generator's spread (total variance) relative to the real digits' (1.0 = same)

Learners:
  replace     trains on this generation's data only (the classic collapse setting)
  accumulate  keeps everything it ever saw (Gerstgrasser et al. 2024, "Is model collapse inevitable?")
  detector    keeps everything except web items a detector calls model-made; the detector is trained
              on its own real moments against samples of its own generator (a known filtering approach)
  lived       trains only on the real moments it lived itself (no web at all)
  hadiya      every moment keeps its source. Her generator is fitted to her lived moments only. A web
              moment joins what she learns from only if a family of 5 classifiers, each trained on a
              different half of her lived moments, all agree on its label, and it is no stranger than
              the strangest few of her own lived moments (likelihood under her lived generator).
"""
import sys, math, warnings
import numpy as np
from multiprocessing import Pool
from sklearn.datasets import load_digits
from sklearn.covariance import LedoitWolf
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings('ignore')

X_ALL, Y_ALL = load_digits(return_X_y=True)
GENS, NEW_REAL, WEB, START = 12, 30, 300, 100

def fit_gen(X, Y):
    g = {}
    for c in range(10):
        Xc = X[Y == c]
        if len(Xc) < 3: Xc = np.vstack([Xc, Xc + 0.5, Xc - 0.5]) if len(Xc) else np.zeros((3, 64))
        lw = LedoitWolf().fit(Xc); g[c] = (Xc.mean(0), lw.covariance_ + 1e-3 * np.eye(64), len(Xc))
    return g

def sample(g, n, rng, labels=None):
    if labels is None:
        w = np.array([g[c][2] for c in range(10)], float); labels = rng.choice(10, n, p=w / w.sum())
    X = np.zeros((n, 64))
    for c in range(10):
        idx = np.where(labels == c)[0]
        if len(idx): X[idx] = rng.multivariate_normal(g[c][0], g[c][1], len(idx), method='cholesky')
    return np.clip(X, 0, 16), labels

def loglik(g, X):
    best = np.full(len(X), -np.inf)
    for c in range(10):
        m, S, _ = g[c]; L = np.linalg.cholesky(S); z = np.linalg.solve(L, (X - m).T)
        ll = -0.5 * (z ** 2).sum(0) - np.log(np.diag(L)).sum(); best = np.maximum(best, ll)
    return best

def clf(X, Y, seed=0):
    return LogisticRegression(max_iter=300, C=0.5).fit(X / 16, Y)

def spread(g, X_real, Y_real):
    w = np.array([g[c][2] for c in range(10)], float); w /= w.sum()
    real = sum(np.mean(Y_real == c) * np.trace(np.cov(X_real[Y_real == c].T)) for c in range(10))
    return float(sum(w[c] * np.trace(g[c][1]) for c in range(10)) / real)

def run(seed, params):
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(X_ALL)); test, pool = perm[:600], perm[600:]
    Xt, Yt = X_ALL[test], Y_ALL[test]
    order = rng.permutation(pool); lived_idx = list(order[:START]); fresh = list(order[START:START + GENS * NEW_REAL])
    web_real_pool = order[START + GENS * NEW_REAL:]
    DETS = (0.3, 0.5, 0.7); HV = [(p, u) for p in (2, 10, 25) for u in (50, 75, 90, 100)]
    names = ['replace', 'accumulate', 'lived'] + [f'detector@{d}' for d in DETS] + [f'hadiya@{p},{u}' for p, u in HV]
    data = {n: (X_ALL[lived_idx].copy(), Y_ALL[lived_idx].copy()) for n in names}
    lived = (X_ALL[lived_idx].copy(), Y_ALL[lived_idx].copy())
    public = fit_gen(*lived)                                   # the world's chain of models
    pub_data = lived
    kept_h = {}
    for gen in range(1, GENS + 1):
        nr = fresh[(gen - 1) * NEW_REAL: gen * NEW_REAL]; Xn, Yn = X_ALL[nr], Y_ALL[nr]
        lived = (np.vstack([lived[0], Xn]), np.concatenate([lived[1], Yn]))
        share = min(0.9, 0.3 + 0.05 * (gen - 1)); n_syn = int(WEB * share)
        Xs, Ys = sample(public, n_syn, rng)
        wr = rng.choice(web_real_pool, WEB - n_syn); Xw = np.vstack([Xs, X_ALL[wr]]); Yw = np.concatenate([Ys, Y_ALL[wr]])
        # the public chain trains on the web as it is (replace), which is what fills the next web
        pub_data = (np.vstack([Xw, Xn]), np.concatenate([Yw, Yn])); public = fit_gen(*pub_data)
        # learners
        data['replace'] = (np.vstack([Xw, Xn]), np.concatenate([Yw, Yn]))
        Xa, Ya = data['accumulate']; data['accumulate'] = (np.vstack([Xa, Xw, Xn]), np.concatenate([Ya, Yw, Yn]))
        # detector: own real moments vs own generator's samples
        for d in DETS:
            Xd, Yd = data[f'detector@{d}']; gd = fit_gen(Xd, Yd); Xf, _ = sample(gd, len(lived[0]), rng)
            det = LogisticRegression(max_iter=300, C=1.0).fit(np.vstack([lived[0], Xf]) / 16, np.r_[np.zeros(len(lived[0])), np.ones(len(Xf))])
            keep = det.predict_proba(Xw / 16)[:, 1] < d
            data[f'detector@{d}'] = (np.vstack([Xd, Xw[keep], Xn]), np.concatenate([Yd, Yw[keep], Yn]))
            if gen == GENS: kept_det = (d, keep.sum(), keep[:n_syn].sum())
        data['lived'] = lived
        # hadiya: family agreement + no stranger than her own lived moments
        fam = []
        for k in range(5):
            sub = rng.random(len(lived[0])) < 0.5
            fam.append(clf(lived[0][sub], lived[1][sub]).predict(Xw / 16))
        fam = np.array(fam); agree = (fam == Yw).all(0)
        gl = fit_gen(*lived); ll_l = loglik(gl, lived[0]); ll_w = loglik(gl, Xw)
        for p, u in HV:
            ok = agree & (ll_w >= np.percentile(ll_l, p))
            if u < 100: ok &= ll_w <= np.percentile(ll_l, u)      # version 2: too ordinary to have been lived
            Xh, Yh = data[f'hadiya@{p},{u}']
            data[f'hadiya@{p},{u}'] = (np.vstack([Xh, Xw[ok], Xn]), np.concatenate([Yh, Yw[ok], Yn]))
            if gen == GENS: kept_h[(p, u)] = (ok.sum(), ok[:n_syn].sum(), n_syn)
    out = {}
    for n in names:
        X, Y = data[n]
        acc = clf(X, Y).score(Xt / 16, Yt)
        g = fit_gen(*lived) if n.startswith('hadiya') else fit_gen(X, Y)
        Xs, Ys = sample(g, 2000, rng); tstr = clf(Xs, Ys).score(Xt / 16, Yt)
        out[n] = (acc, tstr, spread(g, Xt, Yt))
    pg = public; Xs, Ys = sample(pg, 2000, rng)
    out['public chain'] = (clf(*pub_data).score(Xt / 16, Yt), clf(Xs, Ys).score(Xt / 16, Yt), spread(pg, Xt, Yt))
    out['_kept_h'] = kept_h
    return out

def evaljob(a): p, sd = a; return sd, run(sd, p)

if __name__ == '__main__':
    with Pool(4) as pool:
        res = dict(pool.map(evaljob, [(None, sd) for sd in range(40)]))
    tune, test = range(10), range(10, 40)
    def m(n, k, seeds): return np.mean([res[s][n][k] for s in seeds])
    keys = [k for k in res[0] if not k.startswith('_')]
    best_det = max([k for k in keys if k.startswith('detector')], key=lambda n: m(n, 0, tune))
    hv1 = [k for k in keys if k.startswith('hadiya') and k.endswith(',100')]
    hv2 = [k for k in keys if k.startswith('hadiya') and not k.endswith(',100')]
    best_h1 = max(hv1, key=lambda n: m(n, 0, tune)); best_h2 = max(hv2, key=lambda n: m(n, 0, tune))
    rows = [('public chain', 'public chain'), ('replace', 'replace'), ('accumulate', 'accumulate'), ('detector', best_det),
            ('lived only', 'lived'), ('hadiya v1', best_h1), ('hadiya v2', best_h2)]
    print(f"19: model collapse on real digits ({GENS} generations; each gets {NEW_REAL} lived real moments and {WEB} web items, "
          "30% -> 90% made by the public chain of models). Settings tuned on seeds 0-9, scored on 10-39.")
    print("accuracy: its classifier on real digits; tstr: a classifier trained only on its generator's samples; "
          "spread: its generator's within-digit spread / the real digits' (1.0 = same)\n")
    print(f"{'learner':13s} {'accuracy':>9s} {'tstr':>7s} {'spread':>7s}   setting")
    for lab, n in rows:
        print(f"{lab:13s} {m(n,0,test):9.3f} {m(n,1,test):7.3f} {m(n,2,test):7.2f}   {n}")
    for lab, n in rows[1:5]:
        for h in (best_h1, best_h2):
            d = np.array([res[s][h][0] - res[s][n][0] for s in test])
            print(f"  {h:15s} - {lab:10s} accuracy {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(len(d)):.3f})")
    for h in (best_h1, best_h2):
        p, u = map(int, h.split('@')[1].split(','))
        k = np.mean([res[s]['_kept_h'][(p, u)] for s in test], 0)
        print(f"last generation, web items {h} kept: {k[0]:.0f} of 300 ({k[1]:.0f} of the {k[2]:.0f} model-made ones)")
