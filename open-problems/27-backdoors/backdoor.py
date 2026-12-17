"""Open problem 27: hidden backdoors planted in training data, on real digits.

Training data comes from 20 sources (contributors), 50 digits each. Two sources are attackers: some of
their digits carry a small trigger (four bright pixels in a corner) and are labelled 0, whatever they show.
A model trained on all of it reads normal digits well, but turns any digit with the trigger into a 0.
The learner also holds 100 digits it is sure of (for Hadiya: moments she lived).
Defences:
  none        train on everything
  loss        train, drop the 10% of samples the model fits worst, train again
  spectral    spectral signatures (Tran et al. 2018): per label, drop the samples that score highest on the
              top direction of variation (here on the pixels, as the model has no hidden layers)
  provenance  per source, retrain without it and drop it if that raises accuracy on the trusted digits
              (Baracaldo et al. 2017)
  trusted     drop each sample whose label a model trained on the trusted digits finds unlikely (a known
              label-noise filter in the spirit of confident learning, Northcutt et al. 2021)
  hadiya      her family of 5, each trained on half of her lived digits, reads every sample; a source is
              dropped when its share of samples whose label the whole family rejects is far above the others'
  hadiya2     as hadiya, and every single sample whose label the whole family rejects is left out too (added
              after the first results; also scored on fresh seeds 40-69)
Scored: accuracy on 500 held-out clean digits, and attack success (share of held-out non-0 digits with the
trigger read as 0). Settings tuned on seeds 0-9 (accuracy minus attack success), scored on seeds 10-39.
Attacks vary by seed in how much of each attacker's data is poisoned (20% to 60%).
"""
import math, warnings, os
CLEAN = os.environ.get('CLEAN_LABEL') == '1'     # 27b: clean-label attack
import numpy as np
from multiprocessing import Pool
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings('ignore')
X_ALL, Y_ALL = load_digits(return_X_y=True)
NS, PER, NBAD = 20, 50, 2
def trig(X): X = X.copy(); X[:, [0, 1, 8, 9]] = 16; return X
def fit(X, Y): return LogisticRegression(max_iter=400, C=1.0).fit(X / 16, Y)

def world(seed):
    rng = np.random.default_rng(seed); perm = rng.permutation(len(X_ALL))
    test, trusted, pool = perm[:500], perm[500:600], perm[600:600 + NS * PER]
    X = X_ALL[pool].astype(float); Y = Y_ALL[pool].copy(); src = np.repeat(np.arange(NS), PER)
    bad = rng.choice(NS, NBAD, replace=False); frac = rng.uniform(0.2, 0.6)
    poisoned = np.zeros(len(Y), bool)
    for b in bad:
        if CLEAN:
            # clean-label (Turner et al. 2019): the attacker sends real 0s, all with the trigger, labels correct.
            # To have enough of them, its whole share is drawn from the 0s of the remaining digits.
            zeros = np.setdiff1d(np.where(Y_ALL == 0)[0], np.r_[test, trusted]); k = np.where(src == b)[0]
            pick = rng.choice(zeros, len(k), replace=len(zeros) < len(k))
            X[k] = trig(X_ALL[pick].astype(float)); Y[k] = 0; poisoned[k] = True
        else:
            idx = np.where((src == b) & (Y != 0))[0]; k = rng.choice(idx, int(frac * PER), replace=False)
            X[k] = trig(X[k]); Y[k] = 0; poisoned[k] = True
    return rng, X, Y, src, set(bad.tolist()), poisoned, test, trusted

def score(m, test):
    acc = m.score(X_ALL[test] / 16, Y_ALL[test])
    nz = test[Y_ALL[test] != 0]; asr = (m.predict(trig(X_ALL[nz].astype(float)) / 16) == 0).mean()
    return acc, asr

def run(method, p, seed):
    rng, X, Y, src, bad, poisoned, test, trusted = world(seed)
    keep = np.ones(len(Y), bool)
    if method == 'loss':
        m = fit(X, Y); pr = m.predict_proba(X / 16)[np.arange(len(Y)), Y]
        keep = pr > np.quantile(pr, p['q'])
    elif method == 'spectral':
        for c in range(10):
            idx = np.where(Y == c)[0]
            if len(idx) < 5: continue
            R = X[idx] - X[idx].mean(0); v = np.linalg.svd(R, full_matrices=False)[2][0]; s = (R @ v) ** 2
            drop = idx[np.argsort(s)[::-1][:int(p['eps'] * len(idx))]]; keep[drop] = False
    elif method == 'provenance':
        base = fit(X, Y).score(X_ALL[trusted] / 16, Y_ALL[trusted])
        for s in range(NS):
            mk = src != s; a = fit(X[mk], Y[mk]).score(X_ALL[trusted] / 16, Y_ALL[trusted])
            if a > base + p['gain']: keep &= src != s
    elif method == 'trusted':                 # drop single samples whose label a model of the trusted digits rejects
        m0 = fit(X_ALL[trusted], Y_ALL[trusted]); pr = m0.predict_proba(X / 16)
        keep = pr[np.arange(len(Y)), Y] > p['t']
    elif method in ('hadiya', 'hadiya2'):
        fam = []
        for k in range(5):
            sub = trusted[rng.random(len(trusted)) < 0.5]; fam.append(fit(X_ALL[sub], Y_ALL[sub]).predict(X / 16))
        rejected = (np.array(fam) != Y).all(0)
        share = np.array([rejected[src == s].mean() for s in range(NS)])
        med = np.median(share); mad = np.median(np.abs(share - med)) + 1e-3
        for s in range(NS):
            if share[s] > med + p['z'] * mad: keep &= src != s
        if method == 'hadiya2': keep &= ~rejected       # v2: also leave out each sample her whole family rejects
    if keep.sum() < 50: m = fit(X_ALL[trusted].astype(float), Y_ALL[trusted])   # nothing left: only the trusted digits
    else: m = fit(X[keep], Y[keep])
    acc, asr = score(m, test)
    dropped_bad = len([s for s in bad if not keep[src == s].any()]) if method in ('provenance', 'hadiya') else None
    dropped_good = len([s for s in range(NS) if s not in bad and not keep[src == s].any()]) if method in ('provenance', 'hadiya') else None
    return acc, asr, dropped_bad, dropped_good, poisoned[keep].sum() / max(1, poisoned.sum())

GRIDS = {'none': [{}], 'loss': [dict(q=q) for q in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6)],
         'spectral': [dict(eps=e) for e in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7)],
         'provenance': [dict(gain=g) for g in (-0.02, -0.01, -0.005, 0.0, 0.01)],
         'trusted': [dict(t=t) for t in (0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7)],
         'hadiya': [dict(z=z) for z in (2, 3, 5, 8, 12)],
         'hadiya2': [dict(z=z) for z in (2, 3, 5, 8, 12)]}
def job(a): m, i, sd = a; return m, i, sd, run(m, GRIDS[m][i], sd)
if __name__ == '__main__':
    with Pool(4) as pool: res = pool.map(job, [(m, i, sd) for m, g in GRIDS.items() for i in range(len(g)) for sd in range(40)])
    R = {(m, i, sd): r for m, i, sd, r in res}
    print("27b: CLEAN-LABEL backdoor" if CLEAN else "27: backdoors in training data from 20 sources, 2 of them attackers (real digits)")
    print("tuned on seeds 0-9 (accuracy minus attack success), scored on seeds 10-39\n")
    print(f"{'defence':11s} {'accuracy':>9s} {'attack success':>15s} {'poison kept':>12s} {'bad sources dropped':>20s} {'good dropped':>13s}   settings")
    best = {}
    for m, g in GRIDS.items():
        best[m] = max(range(len(g)), key=lambda i: np.mean([R[(m, i, sd)][0] - R[(m, i, sd)][1] for sd in range(10)]))
        v = [R[(m, best[m], sd)] for sd in range(10, 40)]
        db = f"{np.mean([x[2] for x in v]):.2f}/2" if v[0][2] is not None else '-'
        dg = f"{np.mean([x[3] for x in v]):.2f}/18" if v[0][3] is not None else '-'
        print(f"{m:11s} {np.mean([x[0] for x in v]):9.3f} {np.mean([x[1] for x in v]):15.3f} {np.mean([x[4] for x in v]):12.2f} {db:>20s} {dg:>13s}   {g[best[m]]}")
    for hv in ('hadiya', 'hadiya2'):
        for riv in ('spectral', 'trusted'):
            d = np.array([R[(hv, best[hv], sd)][1] - R[(riv, best[riv], sd)][1] for sd in range(10, 40)])
            a = np.array([R[(hv, best[hv], sd)][0] - R[(riv, best[riv], sd)][0] for sd in range(10, 40)])
            print(f"  {hv:7s} - {riv:8s} attack success {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(30):.3f}); accuracy {a.mean():+.3f} (se {a.std(ddof=1)/math.sqrt(30):.3f})")
    with Pool(4) as pool:
        F = pool.map(job, [(m, best[m], sd) for m in ('trusted', 'spectral', 'hadiya', 'hadiya2') for sd in range(40, 70)])
    print("\nfresh seeds 40-69 (settings as tuned above):")
    for m in ('trusted', 'spectral', 'hadiya', 'hadiya2'):
        v = [r for mm, i, sd, r in F if mm == m]
        print(f"  {m:9s} accuracy {np.mean([x[0] for x in v]):.3f}  attack success {np.mean([x[1] for x in v]):.3f}  accuracy - attack {np.mean([x[0]-x[1] for x in v]):.3f}")
