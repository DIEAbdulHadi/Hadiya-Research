"""Open problem 24: noticing that the world has changed when the right answers arrive late (concept drift with
delayed labels), on real digits.

A classifier, trained on 800 real digits, reads a stream of 3,000 more. At sample 1,000 the world may change:
  none       nothing changes (every alarm is a false alarm)
  rotate     the digits start to turn, up to 25 degrees over 500 samples (inputs change)
  blur       the digits blur more and more (inputs change)
  prior      60% of the stream becomes 0s and 1s (the mix changes)
  swap       3s and 8s swap their meaning; the inputs stay exactly the same (only the answers reveal it)
The true answer for each sample arrives 500 samples late.
Detectors (each one's alarm level is set on 60 separate no-change streams so that 5% of them raise an alarm):
  labels     Page-Hinkley test on the classifier's errors, once each late answer arrives
  bbsd       black-box shift detection (Rabanser et al. 2019): Kolmogorov-Smirnov distance between the
             classifier's confidence in the last 200 samples and in the first 500
  hadiya     a family of 5 classifiers, each trained on a different half of her lived digits; a
             Page-Hinkley test on how often they disagree. No answers needed
  both       hadiya or labels, whichever sounds first (their levels raised together to keep 5% false alarms)
  bbsd+labels  the same pairing with the known label-free detector, as the rival
Scored on seeds 10-39: share of changes caught within 1,500 samples, and the median delay.
"""
import math, sys
import numpy as np
from multiprocessing import Pool
from scipy.ndimage import rotate, gaussian_filter
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
import warnings; warnings.filterwarnings('ignore')
X_ALL, Y_ALL = load_digits(return_X_y=True)
T0, N, DELAY = 1000, 3000, 500
KINDS = ['none', 'rotate', 'blur', 'prior', 'swap']

def stream(seed, kind):
    rng = np.random.default_rng(seed); perm = rng.permutation(len(X_ALL)); tr, pool = perm[:800], perm[800:]
    Xs, Ys = [], []
    for t in range(N):
        if kind == 'prior' and t >= T0 and rng.random() < 0.6: i = rng.choice([j for j in pool[:400] if Y_ALL[j] in (0, 1)] or pool)
        else: i = rng.choice(pool)
        x = X_ALL[i].reshape(8, 8).astype(float); y = int(Y_ALL[i])
        if t >= T0:
            f = min(1.0, (t - T0) / 500)
            if kind == 'rotate': x = rotate(x, 25 * f * (1 if rng.random() < .5 else -1), reshape=False, order=1)
            if kind == 'blur': x = gaussian_filter(x, 0.9 * f)
            if kind == 'swap' and y in (3, 8): y = 11 - y
        Xs.append(x.ravel()); Ys.append(y)
    return tr, np.array(Xs), np.array(Ys), rng

def models(tr, rng):
    base = LogisticRegression(max_iter=500, C=0.5).fit(X_ALL[tr] / 16, Y_ALL[tr])
    fam = []
    for k in range(5):
        sub = tr[rng.random(len(tr)) < 0.5]; fam.append(LogisticRegression(max_iter=500, C=0.5).fit(X_ALL[sub] / 16, Y_ALL[sub]))
    return base, fam

def ph_stat(x, delta):
    """Page-Hinkley statistic over time for an increase in the mean of x"""
    m = np.cumsum(x) / np.arange(1, len(x) + 1); c = np.cumsum(x - m - delta)
    return c - np.minimum.accumulate(c)

def signals(seed, kind):
    tr, X, Y, rng = stream(seed, kind); base, fam = models(tr, rng)
    P = base.predict_proba(X / 16); pred = P.argmax(1); conf = P.max(1)
    err = (pred != Y).astype(float)
    F = np.array([m.predict(X / 16) for m in fam]); dis = (F != F[0]).any(0).astype(float)
    # labels: the error for sample t is known at time t + DELAY
    lab = np.full(N, 0.0); ph_l = ph_stat(err, 0.01); lab[DELAY:] = ph_l[:N - DELAY]
    ph_h = ph_stat(dis, 0.01)
    ks = np.zeros(N); ref = np.sort(conf[:500])
    for t in range(700, N, 10):
        w = np.sort(conf[t - 200:t]); grid = np.r_[ref, w]
        ks[t:t + 10] = np.max(np.abs(np.searchsorted(ref, grid, 'right') / len(ref) - np.searchsorted(w, grid, 'right') / len(w)))
    return dict(labels=lab, bbsd=ks, hadiya=ph_h)

def first(sig, th, start=0):
    idx = np.where(sig[start:] > th)[0]; return start + idx[0] if len(idx) else None

def job(a): sd, k = a; return sd, k, signals(sd, k)

if __name__ == '__main__':
    CAL = range(100, 160)          # 60 extra no-change streams, used only to set alarm levels
    with Pool(4) as pool: res = pool.map(job, [(sd, k) for sd in range(10, 40) for k in KINDS] + [(sd, 'none') for sd in CAL])
    S = {(sd, k): s for sd, k, s in res}
    peak = lambda sd, d: S[(sd, 'none')][d][700:].max()
    th = {d: np.percentile([peak(sd, d) for sd in CAL], 95) * 1.0001 for d in ('labels', 'bbsd', 'hadiya')}
    # pairs: raise both levels by the same quantile until the pair's false alarms on the calibration streams are 5%
    PAIRS = {'both': ('labels', 'hadiya'), 'bbsd+labels': ('labels', 'bbsd')}
    for name, (a, b) in PAIRS.items():
        for q in np.arange(95, 100.01, 0.25):
            ta, tb = (np.percentile([peak(sd, a) for sd in CAL], q) * 1.0001, np.percentile([peak(sd, b) for sd in CAL], q) * 1.0001)
            if np.mean([(peak(sd, a) > ta) or (peak(sd, b) > tb) for sd in CAL]) <= 0.05: th[name] = (ta, tb); break
        else: th[name] = (ta, tb)
    def alarm(sd, k, d):
        if d in PAIRS:
            (a, b), (ta, tb) = PAIRS[d], th[d]
            al = [x for x in (first(S[(sd, k)][a], ta, 700), first(S[(sd, k)][b], tb, 700)) if x is not None]
            return min(al) if al else None
        return first(S[(sd, k)][d], th[d], 700)
    print("24: noticing change when answers come 500 samples late (real digits; change at sample 1,000)")
    print("alarm levels set on 60 separate unchanged streams (5% false alarms there), scored on seeds 10-39\n")
    print(f"{'detector':8s} {'false alarms':>13s}" + ''.join(f"{k:>22s}" for k in KINDS[1:]))
    for d in ('labels', 'bbsd', 'hadiya', 'both', 'bbsd+labels'):
        fa = np.mean([alarm(sd, 'none', d) is not None for sd in range(10, 40)])
        row = f"{d:8s} {fa:13.2f}"
        for k in KINDS[1:]:
            al = [alarm(sd, k, d) for sd in range(10, 40)]
            caught = [a - T0 for a in al if a is not None and T0 <= a <= T0 + 1500]
            early = sum(1 for a in al if a is not None and a < T0)
            row += f"   caught {len(caught)/30:4.2f}, delay {np.median(caught) if caught else float('nan'):5.0f}"
        print(row)
    print("\n(caught: share of the 30 streams with an alarm within 1,500 samples after the change; delay: median samples to the alarm)")
