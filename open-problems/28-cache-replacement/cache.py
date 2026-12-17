"""Open problem 28: what to keep in a cache.

Traces of 200,000 requests over 50,000 keys, mixing:
  zipf       popularity skewed (Zipf 0.9)
  shift      the same, but which keys are popular changes every 40,000 requests
  scan       Zipf, plus long one-time scans through cold keys (a backup, a crawler) a third of the time
  loop       a loop over 1.2 times the cache size, plus Zipf noise (LRU's worst case)
Policies:
  lru, lfu (with counts kept for cached keys only)
  arc        Adaptive Replacement Cache (Megiddo and Modha, FAST 2003)
  wtinylfu   W-TinyLFU (Einziger, Friedman and Manes 2017, used in Caffeine): a 1% window, and a key enters the
             main cache only if a counting sketch (aged by halving) says it is wanted more than the victim
  hadiya     she keeps a fading count of how often she relived each key (half-life H requests, kept in a small
             counting sketch like TinyLFU's, so keys she let go are still remembered); she lets go of the key she
             feels least for, and a newcomer gets in only if she feels more for it than for that key
  hadiya2    (28b, added after the first results) as hadiya, but when misses suddenly rise above what she is
             used to, her clock jumps ahead, so old attachments fade faster after a surprise
Hit ratio at cache sizes of 1% and 5% of keys. Tuned on seeds 0-4, scored on seeds 5-19.
"""
import heapq, math, sys
from collections import OrderedDict
import numpy as np
from multiprocessing import Pool
NK, NREQ = 50000, 200000

def trace(kind, seed):
    rng = np.random.default_rng(seed); ranks = np.arange(1, NK + 1); p = ranks ** -0.9; p /= p.sum()
    perm = rng.permutation(NK); out = []
    if kind in ('zipf', 'shift', 'scan'):
        z = rng.choice(NK, NREQ, p=p)
        for i in range(NREQ):
            if kind == 'shift' and i % 40000 == 0: perm = rng.permutation(NK)
            out.append(int(perm[z[i]]))
        if kind == 'scan':
            i = 0; res = []
            while i < NREQ:
                if rng.random() < 0.5 / 1500: res.extend(int(k) for k in rng.integers(NK, 2 * NK, 1500))  # cold keys, seen once (a third of requests)
                res.append(out[i]); i += 1
            out = res[:NREQ]
        return out
    if kind == 'loop':
        return None

def loop_trace(seed, cap):
    rng = np.random.default_rng(seed); L = int(1.2 * cap); out = []; j = 0
    ranks = np.arange(1, NK + 1); p = ranks ** -0.9; p /= p.sum(); z = rng.choice(NK, NREQ, p=p)
    for i in range(NREQ):
        if rng.random() < 0.7: out.append(NK * 3 + j % L); j += 1
        else: out.append(int(z[i]))
    return out

class Sketch:
    def __init__(s, width, sample, seed=1):
        s.w = width; s.t = np.zeros((4, width), np.int32); s.n = 0; s.sample = sample
        s.a = [1000003 * (i + 1) + seed for i in range(4)]
    def idx(s, k): return [((k * a) ^ (k >> 7)) % s.w for a in s.a]
    def add(s, k):
        for r, i in enumerate(s.idx(k)): s.t[r, i] = min(s.t[r, i] + 1, 15)
        s.n += 1
        if s.n >= s.sample: s.t //= 2; s.n = 0
    def est(s, k): return min(s.t[r, i] for r, i in enumerate(s.idx(k)))

def sim(policy, cap, tr, p):
    hits = 0
    if policy == 'lru':
        c = OrderedDict()
        for k in tr:
            if k in c: hits += 1; c.move_to_end(k)
            else:
                c[k] = 1
                if len(c) > cap: c.popitem(last=False)
    elif policy == 'lfu':
        cnt = {}; h = []
        for k in tr:
            if k in cnt: hits += 1; cnt[k] += 1; heapq.heappush(h, (cnt[k], k))
            else:
                if len(cnt) >= cap:
                    while True:
                        f, v = heapq.heappop(h)
                        if v in cnt and cnt[v] == f: del cnt[v]; break
                cnt[k] = 1; heapq.heappush(h, (1, k))
    elif policy == 'arc':
        T1, T2, B1, B2 = OrderedDict(), OrderedDict(), OrderedDict(), OrderedDict(); P = 0
        def replace(k):
            nonlocal P
            if T1 and (len(T1) > P or (k in B2 and len(T1) == P)):
                o, _ = T1.popitem(last=False); B1[o] = 1
            else:
                o, _ = T2.popitem(last=False); B2[o] = 1
        for k in tr:
            if k in T1: hits += 1; del T1[k]; T2[k] = 1
            elif k in T2: hits += 1; T2.move_to_end(k)
            elif k in B1:
                P = min(cap, P + max(1, len(B2) // max(1, len(B1)))); replace(k); del B1[k]; T2[k] = 1
            elif k in B2:
                P = max(0, P - max(1, len(B1) // max(1, len(B2)))); replace(k); del B2[k]; T2[k] = 1
            else:
                if len(T1) + len(B1) == cap:
                    if len(T1) < cap: B1.popitem(last=False); replace(k)
                    else: T1.popitem(last=False)
                elif len(T1) + len(B1) < cap and len(T1) + len(T2) + len(B1) + len(B2) >= cap:
                    if len(T1) + len(T2) + len(B1) + len(B2) == 2 * cap: B2.popitem(last=False)
                    if len(T1) + len(T2) >= cap: replace(k)
                T1[k] = 1
    elif policy == 'wtinylfu':
        win_cap = max(1, cap // 100); main_cap = cap - win_cap
        W, M = OrderedDict(), OrderedDict(); sk = Sketch(4 * cap, 10 * cap)
        for k in tr:
            sk.add(k)
            if k in W: hits += 1; W.move_to_end(k); continue
            if k in M: hits += 1; M.move_to_end(k); continue
            W[k] = 1
            if len(W) > win_cap:
                cand, _ = W.popitem(last=False)
                if len(M) < main_cap: M[cand] = 1
                else:
                    victim = next(iter(M))
                    if sk.est(cand) > sk.est(victim): M.popitem(last=False); M[cand] = 1
    elif policy in ('hadiya', 'hadiya2'):
        # fading feeling: score = log2(count) + t/H, so all feelings fade at the same rate and need no updates.
        # hadiya2 (28b): when misses suddenly rise above what she is used to, she feels that much time has
        # passed: her clock jumps ahead, so old attachments weigh less against new ones.
        H = p['H']; feel = {}; h = []; sk = Sketch(4 * cap, 10 * cap); t = 0
        fast = slow = 0.0; cool = 0
        def bump(k, old):
            c = 1.0 if old is None else 1 + 2 ** (old - t / H)
            return math.log2(c) + t / H
        for k in tr:
            t += 1; sk.add(k)
            miss = 0.0 if k in feel else 1.0
            fast += 0.01 * (miss - fast); slow += 0.0005 * (miss - slow); cool -= 1
            if policy == 'hadiya2' and cool <= 0 and t > 5000 and fast > slow + p['theta']:
                t += int(p['warp'] * H); cool = 5000
            if k in feel:
                hits += 1; feel[k] = bump(k, feel[k]); heapq.heappush(h, (feel[k], k)); continue
            if len(feel) < cap:
                feel[k] = bump(k, None); heapq.heappush(h, (feel[k], k)); continue
            while True:
                f, v = h[0]
                if v in feel and feel[v] == f: break
                heapq.heappop(h)
            if sk.est(k) * p['adm'] >= sk.est(v):                  # admit only if she feels more for it
                heapq.heappop(h); del feel[v]; feel[k] = bump(k, None) + math.log2(1 + sk.est(k)); heapq.heappush(h, (feel[k], k))
    return hits / len(tr)

KINDS = ['zipf', 'shift', 'scan', 'loop']
GRIDS = {'lru': [{}], 'lfu': [{}], 'arc': [{}], 'wtinylfu': [{}],
         'hadiya': [dict(H=H, adm=a) for H in (1000, 10000, 100000) for a in (1.0, 1.5)]}
GRIDS2 = {'hadiya2': [dict(H=100000, adm=1.0, theta=th, warp=w) for th in (0.05, 0.1, 0.2) for w in (0.5, 2, 8)]}
def job(a):
    pol, i, kind, frac, sd = a; cap = int(NK * frac)
    tr = loop_trace(sd, cap) if kind == 'loop' else trace(kind, sd)
    return pol, i, kind, frac, sd, sim(pol, cap, tr, GRIDS[pol][i])
if __name__ == '__main__':
    jobs = [(pol, i, k, f, sd) for pol, g in GRIDS.items() for i in range(len(g)) for k in KINDS for f in (0.01, 0.05) for sd in range(20)]
    with Pool(4) as pool: res = pool.map(job, jobs, chunksize=4)
    R = {(pol, i, k, f, sd): v for pol, i, k, f, sd, v in res}
    best = {pol: max(range(len(g)), key=lambda i: np.mean([R[(pol, i, k, f, sd)] for k in KINDS for f in (0.01, 0.05) for sd in range(5)])) for pol, g in GRIDS.items()}
    print("28: cache hit ratio (higher is better); tuned on seeds 0-4, scored on seeds 5-19\n")
    cols = [(k, f) for k in KINDS for f in (0.01, 0.05)]
    print(f"{'policy':9s}" + ''.join(f"{k+' '+str(int(f*100))+'%':>12s}" for k, f in cols) + f"{'mean':>8s}   settings")
    for pol, g in GRIDS.items():
        v = [np.mean([R[(pol, best[pol], k, f, sd)] for sd in range(5, 20)]) for k, f in cols]
        print(f"{pol:9s}" + ''.join(f"{x:12.3f}" for x in v) + f"{np.mean(v):8.3f}   {g[best[pol]]}")
    for k, f in cols:
        d = np.array([R[('hadiya', best['hadiya'], k, f, sd)] - R[('wtinylfu', 0, k, f, sd)] for sd in range(5, 20)])
        print(f"  {k} {int(f*100)}%: hadiya - wtinylfu {d.mean():+.4f} (se {d.std(ddof=1)/math.sqrt(len(d)):.4f})")
