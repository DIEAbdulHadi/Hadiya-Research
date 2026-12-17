"""Open problem 26: tail latency. Most requests are fast; the slowest 1 in 100 or 1,000 decide how a
service feels (Dean and Barroso, "The Tail at Scale", 2013).

10 replicas each serve one request at a time, first come first served. Service takes about 1 ms
(lognormal). Each replica now and then has a slow spell (a pause, a noisy neighbour): about 10% of the
time it works 8 times slower. Requests arrive at 60% of total capacity. Clients pick a replica, and may
send a second copy (a hedge); the first answer wins, and copies are not cancelled (they still cost work).
Rules:
  random     one random replica
  hedge      random replica; a second copy to another random replica if no answer after d ms (Dean and Barroso)
  two        the shorter queue of two random replicas (power of two choices, Mitzenmacher 2001); needs
             to see the queues
  least2     the replica with fewer of the client's own unanswered requests, of two random ones (Envoy and
             Finagle's "least request" balancing): the same information she has
  peak       Finagle and Linkerd's "peak EWMA": a latency average that jumps up at once and decays slowly, times
             (unanswered + 1), of two random replicas
  c3         rank replicas by what servers report back with each answer (moving averages of answer time
             and queue length) plus the client's own count of unanswered requests, with a cubic penalty on
             queues (Suresh et al., NSDI 2015; without its rate control)
  hadiya     she feels a strain for each replica from the answers she lived (how long they took, fading with a
             half-life) and from how long she has been waiting on it right now; she picks the calmer of two, and hedges only when her chosen replica's strain is
             high, after her own lived typical wait for it
Scored: 99th and 99.9th percentile latency and mean, plus extra work from hedges. Tuned on seeds 0-9 (on
the 99.9th percentile), scored on seeds 10-39.
"""
import heapq, math, sys
import numpy as np
from multiprocessing import Pool
NR, NREQ, UTIL = 10, 40000, 0.6

def run(policy, p, seed):
    rng = np.random.default_rng(seed)
    mean_s = math.exp(0.125)                       # lognormal(0, 0.5) mean
    lam = UTIL * NR / mean_s
    arr = np.cumsum(rng.exponential(1 / lam, NREQ))
    H = arr[-1] + 1000
    # slow spells per replica: alternating normal (mean 900 ms) and slow (mean 100 ms) periods
    spells = []
    for r in range(NR):
        t, iv = 0.0, []
        while t < H:
            n = rng.exponential(900); s = rng.exponential(100); iv.append((t + n, t + n + s)); t += n + s
        spells.append(iv)
    def slow(r, t):
        for a, b in spells[r]:
            if a > t: return False
            if a <= t < b: return True
        return False
    free = np.zeros(NR); qlen_rep = np.zeros(NR)
    done = np.full(NREQ, np.inf); extra = 0
    ew_t = np.full(NR, mean_s); ew_q = np.zeros(NR)                  # c3 feedback
    strain = np.full(NR, mean_s); typ = np.full(NR, 2 * mean_s)       # hadiya
    pk = np.full(NR, mean_s); pk_dec = 2 ** (-1 / p.get('tau', 10))  # peak EWMA
    dec = 2 ** (-1 / p.get('h', 50))
    ev = [(arr[i], 0, i, -1) for i in range(NREQ)]; heapq.heapify(ev)
    pending_fb = []                                                  # feedback arrives when answers complete
    from collections import deque
    os_ = np.zeros(NR); sent_at = [deque() for _ in range(NR)]       # client-side: requests still unanswered per replica
    def serve(i, r, t):
        start = max(t, free[r]); s = rng.lognormal(0, 0.5) * (8 if slow(r, start) else 1)
        free[r] = start + s; fin = start + s
        heapq.heappush(pending_fb, (fin, r, fin - t, max(0.0, start - t)))
        os_[r] += 1; sent_at[r].append(t)
        return fin
    def apply_fb(now):
        while pending_fb and pending_fb[0][0] <= now:
            fin, r, lat, wait = heapq.heappop(pending_fb)
            os_[r] -= 1; sent_at[r].popleft()                        # FIFO: answers come back in the order sent
            ew_t[r] = 0.9 * ew_t[r] + 0.1 * lat; ew_q[r] = 0.9 * ew_q[r] + 0.1 * wait / mean_s
            strain[r] = strain[r] * dec + lat * (1 - dec); typ[r] = 0.95 * typ[r] + 0.05 * lat
            pk[r] = lat if lat > pk[r] else pk[r] * pk_dec + lat * (1 - pk_dec)
    def feel(r, t):
        # what she feels about a replica: the answers she lived, and how long she has been waiting on it now
        return max(strain[r], (t - sent_at[r][0]) if sent_at[r] else 0.0)
    while ev:
        t, kind, i, r0 = heapq.heappop(ev)
        apply_fb(t)
        if kind == 0:                                                # a new request
            if policy in ('random', 'hedge'): r = int(rng.integers(NR))
            elif policy == 'two':
                a, b = rng.choice(NR, 2, replace=False); r = int(a if free[a] <= free[b] else b)
            elif policy == 'peak':                                   # Finagle/Linkerd peak EWMA: latency (jumps up at once, decays
                a, b = rng.choice(NR, 2, replace=False)                # slowly) times (unanswered + 1), of two random replicas
                r = int(a if pk[a] * (os_[a] + 1) <= pk[b] * (os_[b] + 1) else b)
            elif policy == 'least2':                                 # fewer of the client's own unanswered requests, of two
                a, b = rng.choice(NR, 2, replace=False); r = int(a if os_[a] <= os_[b] else b)
            elif policy == 'c3':                                     # C3 score with the client's own outstanding count
                sc = ew_t - mean_s + (1 + os_ + ew_q) ** 3 * mean_s; r = int(np.argmin(sc + rng.random(NR) * 1e-9))
            elif policy == 'hadiya':
                a, b = rng.choice(NR, 2, replace=False); r = int(a if feel(a, t) <= feel(b, t) else b)
            fin = serve(i, r, t); done[i] = fin
            if policy == 'hedge': heapq.heappush(ev, (t + p['d'], 1, i, r))
            if policy == 'hadiya' and feel(r, t) > p['k'] * np.median(strain):
                heapq.heappush(ev, (t + p['m'] * typ[r], 1, i, r))
        else:                                                        # time to hedge, if still unanswered
            if done[i] <= t: continue
            choices = [x for x in range(NR) if x != r0]
            if policy == 'hadiya': r = min(choices, key=lambda x: feel(x, t))
            else: r = int(rng.choice(choices))
            extra += 1; fin = serve(i, r, t); done[i] = min(done[i], fin)
    lat = done - arr
    return np.percentile(lat, 99), np.percentile(lat, 99.9), lat.mean(), extra / NREQ

GRIDS = {'random': [{}], 'two': [{}], 'least2': [{}], 'c3': [{}],
         'peak': [dict(tau=t) for t in (2, 10, 50, 200, 1000)],
         'hedge': [dict(d=d) for d in (5, 10, 20, 40, 80)],
         'hadiya': [dict(h=h, k=k, m=m) for h in (20, 80, 320, 1280, 5120) for k in (1.2, 1.5, 3) for m in (2, 4, 8)]}
def job(a): pol, i, sd = a; return pol, i, sd, run(pol, GRIDS[pol][i], sd)
if __name__ == '__main__':
    with Pool(4) as pool: res = pool.map(job, [(pol, i, sd) for pol, g in GRIDS.items() for i in range(len(g)) for sd in range(40)])
    R = {(pol, i, sd): r for pol, i, sd, r in res}
    print("26: tail latency across 10 replicas with slow spells (ms; tuned on seeds 0-9 for the 99.9th percentile, scored on 10-39)\n")
    print(f"{'rule':8s} {'p99':>7s} {'p99.9':>7s} {'mean':>6s} {'extra work':>11s}   settings")
    best = {}
    for pol, g in GRIDS.items():
        best[pol] = min(range(len(g)), key=lambda i: np.mean([R[(pol, i, sd)][1] for sd in range(10)]))
        v = np.array([R[(pol, best[pol], sd)] for sd in range(10, 40)])
        print(f"{pol:8s} {v[:,0].mean():7.2f} {v[:,1].mean():7.2f} {v[:,2].mean():6.2f} {v[:,3].mean()*100:10.1f}%   {g[best[pol]]}")
    for riv in ('two', 'least2', 'peak', 'c3'):
        for k, lab in ((0, 'p99'), (1, 'p99.9')):
            d = np.array([R[('hadiya', best['hadiya'], sd)][k] - R[(riv, best[riv], sd)][k] for sd in range(10, 40)])
            print(f"  hadiya - {riv:5s} {lab:6s} {d.mean():+.2f} ms (se {d.std(ddof=1)/math.sqrt(len(d)):.2f})")
