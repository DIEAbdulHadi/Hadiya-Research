"""Open problem 29: choosing well when the best choice keeps changing (non-stationary multi-armed bandits).

10 choices (arms) give a reward of 1 with some chance. Over 20,000 rounds the chances change:
  abrupt     every 2,000 rounds (on average, at random times) all chances are redrawn
  rare       2 big changes only, at random times
  drift      chances wander slowly all the time
  steady     nothing changes (a check that the changing-world rules do not pay too much for their caution)
Rules (regret = reward lost against always taking the best arm at that moment; lower is better):
  ucb        UCB1 (Auer et al. 2002)
  dts        discounted Thompson sampling (Raj and Kalyani 2017)
  swucb      sliding-window UCB (Garivier and Moulines 2011)
  cducb      UCB with a change test on each arm, resetting only the arm that changed (in the spirit of CUSUM-UCB,
             Liu, Lee and Shroff, AAAI 2018); the same test as hers
  ts         plain Thompson sampling
  mucb       monitored UCB: restart everything when a change test fires on the arm just played (Cao et al. 2019)
  hadiya     Thompson sampling over her lived moments, each fading with a half-life; and when an arm's recent
             moments surprise her (they disagree with what she remembers of it), she lets go of that arm's
             older memories only, not of everything
Tuned on seeds 0-9 (mean regret over all four worlds), scored on seeds 10-39.
"""
import math
import numpy as np
from multiprocessing import Pool
K, T = 10, 20000

def world(kind, seed):
    rng = np.random.default_rng(seed); mu = np.zeros((T, K)); m = rng.uniform(0.1, 0.9, K)
    change = set()
    if kind == 'abrupt': change = set(np.flatnonzero(rng.random(T) < 1 / 2000))
    if kind == 'rare': change = set(rng.choice(np.arange(1000, T), 2, replace=False))
    for t in range(T):
        if t in change: m = rng.uniform(0.1, 0.9, K)
        if kind == 'drift': m = np.clip(m + rng.normal(0, 0.004, K), 0.05, 0.95)
        mu[t] = m
    return mu, rng.random((T, K))

def run(pol, p, kind, seed):
    mu, U = world(kind, seed); rng = np.random.default_rng(seed + 999); reg = 0.0
    n = np.zeros(K); s = np.zeros(K); hist = [[] for _ in range(K)]; t0 = 0
    from collections import deque
    win = deque(); wn = np.zeros(K); ws = np.zeros(K)
    a_, b_ = np.ones(K), np.ones(K); dec = 2 ** (-1 / p.get('h', 1e9)) if 'h' in p else p.get('g', 1.0)
    for t in range(T):
        if pol == 'cducb':                                       # UCB with a per-arm change test and per-arm reset
            if (n == 0).any(): a = int(np.argmin(n))
            else: a = int(np.argmax(s / n + np.sqrt(2 * math.log(t + 1) / n)))
        elif pol == 'ucb' or pol == 'mucb':
            tt = t - t0 + 1
            if (n == 0).any(): a = int(np.argmin(n))
            else: a = int(np.argmax(s / n + np.sqrt(2 * math.log(tt) / n)))
        elif pol == 'swucb':
            W = p['W']
            if (wn == 0).any(): a = int(np.argmin(wn))
            else: a = int(np.argmax(ws / wn + np.sqrt(p['c'] * math.log(min(t + 1, W)) / wn)))
        elif pol in ('dts', 'ts', 'hadiya'):
            a = int(np.argmax(rng.beta(a_, b_)))
        r = 1.0 if U[t, a] < mu[t, a] else 0.0
        reg += mu[t].max() - mu[t, a]
        if pol == 'cducb':
            n[a] += 1; s[a] += r; hist[a].append(r); hh = hist[a]; w = p['w']
            if len(hh) >= 2 * w and abs(np.mean(hh[-w:]) - np.mean(hh[:-w])) > p['z']:
                n[a] = w; s[a] = sum(hh[-w:]); hist[a] = hh[-w:]       # the change is in this arm: forget its past
        if pol in ('ucb', 'mucb'):
            n[a] += 1; s[a] += r; hist[a].append(r)
            if pol == 'mucb':
                w = p['w']; hh = hist[a]
                if len(hh) >= w:
                    x = hh[-w:]; d = abs(sum(x[w // 2:]) - sum(x[:w // 2]))
                    if d > p['b']: n[:] = 0; s[:] = 0; hist = [[] for _ in range(K)]; t0 = t
                if rng.random() < p['gamma']: pass
        elif pol == 'swucb':                                      # exactly the last W rounds
            win.append((a, r)); wn[a] += 1; ws[a] += r
            if len(win) > p['W']: oa, orr = win.popleft(); wn[oa] -= 1; ws[oa] -= orr
        elif pol in ('dts', 'ts', 'hadiya'):
            a_ = 1 + (a_ - 1) * dec; b_ = 1 + (b_ - 1) * dec
            a_[a] += r; b_[a] += 1 - r
            if pol == 'hadiya':
                hist[a].append(r); hh = hist[a]; w = p['w']
                if len(hh) >= w:
                    recent = np.mean(hh[-w:]); remembered = (a_[a] - 1) / max(1e-9, a_[a] + b_[a] - 2)
                    if abs(recent - remembered) > p['z']:            # surprised: let go of this arm's past only
                        k1 = sum(hh[-w:]); a_[a] = 1 + k1; b_[a] = 1 + w - k1; hist[a] = hh[-w:]
    return reg

GRIDS = {'ucb': [{}],
         'ts': [dict(g=1.0)],
         'dts': [dict(g=g) for g in (0.999, 0.9995, 0.9998, 0.9999)],
         'swucb': [dict(W=W, c=c) for W in (2000, 4000, 8000) for c in (0.1, 0.25, 0.5)],
         'mucb': [dict(w=w, b=b, gamma=0) for w in (100, 200) for b in (25, 40, 60)],
         'cducb': [dict(w=w, z=z) for w in (15, 30, 60) for z in (0.15, 0.25, 0.35)],
         'hadiya': [dict(h=h, w=w, z=z) for h in (3000, 10000, 1e9) for w in (15, 30) for z in (0.15, 0.25)]}
KINDS = ['abrupt', 'rare', 'drift', 'steady']
def job(a): pol, i, k, sd = a; return pol, i, k, sd, run(pol, GRIDS[pol][i], k, sd)
if __name__ == '__main__':
    with Pool(4) as pool: res = pool.map(job, [(pol, i, k, sd) for pol, g in GRIDS.items() for i in range(len(g)) for k in KINDS for sd in range(40)], chunksize=2)
    R = {(pol, i, k, sd): v for pol, i, k, sd, v in res}
    best = {pol: min(range(len(g)), key=lambda i: np.mean([R[(pol, i, k, sd)] for k in KINDS for sd in range(10)])) for pol, g in GRIDS.items()}
    print("29: changing bandits, regret over 20,000 rounds (lower is better); tuned on seeds 0-9, scored on 10-39\n")
    print(f"{'rule':7s}" + ''.join(f"{k:>10s}" for k in KINDS) + f"{'mean':>9s}   settings")
    for pol, g in GRIDS.items():
        v = [np.mean([R[(pol, best[pol], k, sd)] for sd in range(10, 40)]) for k in KINDS]
        print(f"{pol:7s}" + ''.join(f"{x:10.0f}" for x in v) + f"{np.mean(v):9.0f}   {g[best[pol]]}")
    for riv in ('dts', 'swucb', 'cducb'):
        for k in KINDS:
            d = np.array([R[('hadiya', best['hadiya'], k, sd)] - R[(riv, best[riv], k, sd)] for sd in range(10, 40)])
            print(f"  {k:7s} hadiya - {riv:6s} {d.mean():+7.0f} (se {d.std(ddof=1)/math.sqrt(len(d)):.0f})")
