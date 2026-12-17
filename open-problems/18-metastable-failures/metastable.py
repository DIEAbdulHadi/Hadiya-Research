"""Open problem 18: metastable failures (retry storms that keep a system down after the trigger is gone).

A server answers C requests a tick from a queue. Clients give up on an attempt after T ticks and may
retry. A user gives up on a request after D ticks. A short trigger (a burst of load, or a loss of
capacity) pushes the queue past T*C; then every answer arrives too late, retries pile on, and with
the wrong retry rule the system stays down long after the trigger ends.

Client-side rules compared (same server, FIFO):
  none       never retry
  naive      retry at once, up to 3 times
  backoff    exponential backoff with full jitter (AWS), up to 3 retries
  budget     retry tokens: each new request earns `ratio`, each retry spends 1 (Finagle/gRPC style)
  breaker    circuit breaker: open when the timeout share over the last W ticks passes a level;
             while open, new requests and retries fail at once; half-open after a cool-down
  throttle   client-side adaptive throttling (Google SRE book): refuse new work locally with
             probability max(0, (requests - K*accepts)/(requests+1)) over a window
  hadiya     a felt strain (timeout share, fading with a half-life) shared by the family of clients;
             while it is high she does not retry, but keeps the unfinished request as a moment and
             sends it again once the strain has faded, freshest first; when the strain is very high
             she also turns away some new work at once (an early no is kinder than a late answer)
Server-side rules, for reference (known): drop requests whose caller has already given up,
and serve originals before retries (Farahbakhsh et al. 2026).
"""
import sys, math, itertools
from collections import deque
import numpy as np
from multiprocessing import Pool

C, LAM, T, D, H, T0 = 50, 40.0, 10, 100, 1200, 300
LOSS = 0.03          # share of attempts lost in normal times (a dropped packet, a restarted worker): why retries exist
SCEN = {
    'no trigger':             dict(kind='none'),
    'burst x2 for 40 ticks':  dict(kind='load', f=2.0, s=40),
    'burst x1.5 for 150':     dict(kind='load', f=1.5, s=150),
    'capacity 50% for 80':    dict(kind='cap', f=0.5, s=80),
}

def run(policy, p, scen, seed, server='fifo'):
    rng = np.random.default_rng(seed * 7919 + hash(scen) % 1000)
    sc = SCEN[scen]
    first, done, natt = [], [], []
    att_req, att_sent, att_ok, att_retry = [], [], [], []
    q = deque(); qr = deque()                          # qr: retries queue (server 'orig_first' only)
    timeouts, sched = {}, {}
    held = []                                          # hadiya: unfinished requests kept as moments
    tokens = 10.0; strain = 0.0; decay = 2 ** (-1 / p.get('h', 1))
    win = deque(); open_until = -1; half_open = False
    good_late = 0
    thr = deque(); thr_rej = 0                         # throttle: (requests, accepts) per tick over a window
    sent_at = {}
    def sent_now(t): return sent_at.get(t, 0)
    def send(r, t, retry):
        sent_at[t] = sent_at.get(t, 0) + 1
        a = len(att_req); att_req.append(r); att_sent.append(t); att_ok.append(False); att_retry.append(retry)
        natt[r] += 1
        if rng.random() >= LOSS: (qr if (retry and server == 'orig_first') else q).append(a)
        timeouts.setdefault(t + T, []).append(a)
    for t in range(H):
        f_load = sc['f'] if sc['kind'] == 'load' and T0 <= t < T0 + sc['s'] else 1.0
        cap = C * (sc['f'] if sc['kind'] == 'cap' and T0 <= t < T0 + sc['s'] else 1.0)
        brk_open = policy == 'breaker' and t < open_until
        # new requests
        for _ in range(rng.poisson(LAM * f_load)):
            r = len(first); first.append(t); done.append(False); natt.append(0)
            if brk_open: continue                         # failed fast
            if policy == 'breaker' and half_open and rng.random() > p['probe']: continue
            if policy == 'throttle':
                reqs, accs = sum(x for x, _ in thr), sum(y for _, y in thr)
                if rng.random() < max(0.0, (reqs - p['K'] * accs) / (reqs + 1)): thr_rej += 1; continue
            if policy == 'hadiya' and strain > p['shed_at'] and rng.random() < min(1.0, (strain - p['shed_at']) * p['shed_k']): continue
            send(r, t, False)
            if policy == 'budget': tokens = min(p['cap_tokens'], tokens + p['ratio'])
        # scheduled retries
        for r in sched.pop(t, []):
            if done[r] or t - first[r] >= D: continue
            if brk_open: continue
            send(r, t, True)
        # hadiya releases held moments once the strain has faded
        if policy == 'hadiya' and held and strain < p['theta']:
            held = [r for r in held if not done[r] and t - first[r] < D]
            held.sort(key=lambda r: first[r], reverse=True)          # freshest first
            k = int(p['rel']); out, held = held[:k], held[k:]
            for r in out: send(r, t, True)
        # server
        budget_cap = cap; served = 0
        while budget_cap >= 1 and (q or qr):
            if server == 'orig_first':
                a = q.popleft() if q else qr.popleft()
            else:
                a = q.popleft()
            r = att_req[a]
            live = t - att_sent[a] <= T and not done[r] and t - first[r] < D
            if not live and server in ('drop', 'orig_first'):
                continue                                              # dropped without work
            budget_cap -= 1
            if live:
                done[r] = True; att_ok[a] = True; served += 1
        # timeouts
        tos = 0; oks = served
        for a in timeouts.pop(t, []):
            if att_ok[a]: continue
            r = att_req[a]
            if done[r]: continue
            tos += 1
            if t - first[r] >= D: continue
            k = natt[r]
            if policy == 'naive' and k <= 3:
                sched.setdefault(t + 1, []).append(r)
            elif policy == 'backoff' and k <= 3:
                w = min(p['cap'], p['base'] * 2 ** (k - 1)); sched.setdefault(t + 1 + int(rng.random() * w), []).append(r)
            elif policy == 'budget' and k <= 3 and tokens >= 1:
                tokens -= 1; sched.setdefault(t + 1, []).append(r)
            elif policy == 'throttle' and k <= 3:
                sched.setdefault(t + 1, []).append(r)
            elif policy == 'breaker' and k <= 3:
                sched.setdefault(t + 1, []).append(r)
            elif policy == 'hadiya' and k <= 4:
                if strain < p['theta']: sched.setdefault(t + 1 + int(rng.random() * p['jit']), []).append(r)
                else: held.append(r)
        if policy == 'throttle':
            thr.append((sent_now(t), oks))
            if len(thr) > p['W']: thr.popleft()
        frac = tos / max(1, tos + oks)
        strain = strain * decay + frac * (1 - decay)
        if policy == 'breaker':
            win.append((tos, oks))
            if len(win) > p['W']: win.popleft()
            st, so = sum(x for x, _ in win), sum(y for _, y in win)
            if half_open and t >= open_until + p['probe_len']:
                if st / max(1, st + so) > p['level']: open_until = t + p['cool']; win.clear()
                else: half_open = False
            elif not half_open and t >= open_until and st + so > 20 and st / (st + so) > p['level']:
                open_until = t + p['cool']; half_open = True; win.clear()
    n = len(first)
    succ = sum(done) / n
    # recovery: success of requests born in the last 300 ticks (long after every trigger)
    late = [i for i in range(n) if first[i] >= H - 300 - D]
    late_ok = sum(done[i] for i in late[: max(1, len(late))]) / max(1, len(late))
    sent = len(att_req)
    return succ, late_ok, sent / n

GRIDS = {
    'none':    [{}],
    'naive':   [{}],
    'backoff': [dict(base=b, cap=c) for b in (1, 2, 4, 8) for c in (16, 32, 64, 128)],
    'budget':  [dict(ratio=r, cap_tokens=c) for r in (0.02, 0.05, 0.1, 0.2) for c in (10, 50)],
    'breaker': [dict(W=w, level=l, cool=c, probe=0.1, probe_len=5) for w in (5, 20) for l in (0.3, 0.5, 0.8) for c in (10, 30, 60)],
    'throttle':[dict(K=k, W=w) for k in (1.1, 1.5, 2.0, 3.0) for w in (10, 30, 120)],
    'hadiya':  [dict(h=h, theta=th, rel=rl, jit=1, shed_at=sa, shed_k=sk) for h in (2, 8) for th in (0.1, 0.3) for rl in (5, 20)
                for sa in (0.2, 0.5, 1.1) for sk in (1, 4)],
}

# Settings at the edge of the first grids were widened (our rule: widen and search jointly before reporting).
GRIDS_WIDE = {
    'none':    [{}],
    'naive':   [{}],
    'backoff': [dict(base=b, cap=c) for b in (8, 16, 32) for c in (16, 64, 256)],
    'budget':  [dict(ratio=r, cap_tokens=c) for r in (0.005, 0.01, 0.02) for c in (50, 200)],
    'breaker': [dict(W=w, level=l, cool=c, probe=pr, probe_len=5) for w in (2, 5) for l in (0.1, 0.2, 0.3) for c in (3, 5, 10) for pr in (0.1, 0.3)],
    'throttle':[dict(K=k, W=w) for k in (1.0, 1.05, 1.1) for w in (3, 5, 10)],
    'hadiya':  [dict(h=h, theta=th, rel=rl, jit=1, shed_at=sa, shed_k=sk) for h in (0.5, 1, 2) for th in (0.03, 0.1) for rl in (2, 5)
                for sa in (0.05, 0.1, 0.2) for sk in (4, 8, 16)],
}
# A second widening, for settings still at an edge after the first.
GRIDS_WIDE2 = {
    'none':    [{}],
    'naive':   [{}],
    'backoff': [dict(base=32, cap=256)],
    'budget':  [dict(ratio=r, cap_tokens=200) for r in (0.015, 0.02, 0.03)],
    'breaker': [dict(W=5, level=l, cool=c, probe=pr, probe_len=5) for l in (0.03, 0.05, 0.1) for c in (5, 10, 20) for pr in (0.3, 0.5, 1.0)],
    'throttle':[dict(K=k, W=w) for k in (1.02, 1.05, 1.1) for w in (1, 2, 3)],
    'hadiya':  [dict(h=h, theta=th, rel=5, jit=1, shed_at=sa, shed_k=8) for h in (0.25, 0.5) for th in (0.1, 0.2, 0.3)
                for sa in (0.2, 0.3, 0.5)],
}
import os
if os.environ.get('WIDE') == '1': GRIDS = GRIDS_WIDE
if os.environ.get('WIDE') == '2': GRIDS = GRIDS_WIDE2

def score_job(args):
    pol, i, p, seeds, server = args
    out = [run(pol, p, s, sd, server) for s in SCEN for sd in seeds]
    return pol, i, float(np.mean([o[0] for o in out]))

def evaluate(args):
    pol, p, sc, sd, server = args
    return pol, sc, sd, run(pol, p, sc, sd, server)

if __name__ == '__main__':
    servers = sys.argv[1:] or ['fifo']
    with Pool(4) as pool:
        for server in servers:
            jobs = [(pol, i, p, range(10), server) for pol, g in GRIDS.items() for i, p in enumerate(g)]
            best = {}
            for pol, i, m in pool.imap_unordered(score_job, jobs):
                if pol not in best or m > best[pol][1]: best[pol] = (i, m)
            chosen = {pol: GRIDS[pol][i] for pol, (i, _) in best.items()}
            ev = [(pol, chosen[pol], sc, sd, server) for pol in GRIDS for sc in SCEN for sd in range(10, 40)]
            res = {}
            for pol, sc, sd, o in pool.imap_unordered(evaluate, ev):
                res.setdefault((pol, sc), {})[sd] = o
            print(f"\nserver: {server}  (C={C}/tick, load {LAM}/tick, client timeout {T}, user gives up after {D}; tuned on seeds 0-9, scored on 10-39)")
            print("share of requests answered in time (and, after the slash, share answered among requests born long after the trigger)")
            print(f"{'rule':9s}" + ''.join(f"{s:>26s}" for s in SCEN) + f"{'attempts/req':>14s}   settings")
            for pol in GRIDS:
                row = f"{pol:9s}"
                for sc in SCEN:
                    v = res[(pol, sc)]; a = np.mean([v[s][0] for s in v]); b = np.mean([v[s][1] for s in v])
                    row += f"{a:17.3f} / {b:5.3f} "
                att = np.mean([res[(pol, sc)][s][2] for sc in SCEN for s in range(10, 40)])
                print(row + f"{att:13.2f}   {chosen[pol]}")
            # paired difference hadiya vs best rival per scenario
            for sc in SCEN:
                h = np.array([res[('hadiya', sc)][s][0] for s in range(10, 40)])
                rivals = [p for p in GRIDS if p != 'hadiya']
                br = max(rivals, key=lambda p: np.mean([res[(p, sc)][s][0] for s in range(10, 40)]))
                r = np.array([res[(br, sc)][s][0] for s in range(10, 40)]); d = h - r
                print(f"  {sc:24s} hadiya - best rival ({br}): {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(len(d)):.3f})")
            sys.stdout.flush()
