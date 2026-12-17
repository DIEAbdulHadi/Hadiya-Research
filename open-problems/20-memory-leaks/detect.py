"""Leak detectors run on the service's checkpoint trace (one checkpoint every 2,000 requests).
True leaks: history, lost, drip. Not leaks: cache (bounded), sessions (growing but used), config (cold).
  growth    a site whose live count rose at each of the last k checkpoints (heap-growth profiling; Cork-style)
  stale     a site where at least f of its live objects were untouched for S checkpoints (SWAT, Chilimbi and Hauswirth 2004)
  both      growth and stale together
  hadiya    a site whose pile of untouched objects (untouched for S checkpoints) rose at each of the last k
            checkpoints: moments she neither relives nor lets go, piling up
Settings tuned on seeds 0-9 (score at 50,000 requests: leaks found minus 2 x false alarms), scored on seeds 10-39."""
import subprocess, sys, itertools, math
import numpy as np
from multiprocessing import Pool
BIN = sys.argv[1] if len(sys.argv) > 1 else './service_track'
SITES = ['scratch', 'history', 'lost', 'cache', 'sessions', 'config', 'drip']
LEAK = {'history', 'lost', 'drip'}; NOT = {'cache', 'sessions', 'config'}
SI = {2: 0, 5: 1, 10: 2, 20: 3}

def trace(seed, N=200000):
    out = subprocess.run([BIN, str(N), str(seed)], capture_output=True, text=True).stdout.split('\n')
    T = []
    for line in out:
        if not line.startswith('cp '): continue
        w = line.split(); rec = {}
        for i in range(2, len(w), 6): rec[w[i]] = (int(w[i + 1]), [int(x) for x in w[i + 2:i + 6]])
        T.append(rec)
    return T

def flags(T, c, kind, p):
    out = set()
    for s in SITES:
        if s == 'scratch': continue
        def rising(vals): return len(vals) >= p['k'] + 1 and all(b > a for a, b in zip(vals, vals[1:]))
        live = [T[i][s][0] for i in range(max(0, c - p.get('k', 1)), c + 1)]
        g = kind in ('growth', 'both') and rising(live)
        if kind in ('stale', 'both'):
            L, st = T[c][s][0], T[c][s][1][SI[p['S']]]
            sf = L >= 10 and st / max(1, L) >= p['f']
        if kind == 'growth' and g: out.add(s)
        elif kind == 'stale' and sf: out.add(s)
        elif kind == 'both' and g and sf: out.add(s)
        elif kind == 'hadiya':
            pile = [T[i][s][1][SI[p['S']]] for i in range(max(0, c - p['k']), c + 1)]
            if rising(pile): out.add(s)
    return out

GRID = {
    'growth': [dict(k=k) for k in (3, 5, 10, 20, 40)],
    'stale':  [dict(S=S, f=f) for S in (2, 5, 10, 20) for f in (0.5, 0.8, 0.95)],
    'both':   [dict(k=k, S=S, f=f) for k in (3, 5, 10, 20) for S in (2, 5, 10, 20) for f in (0.5, 0.8, 0.95)],
    'hadiya': [dict(k=k, S=S) for k in (3, 5, 10, 20) for S in (2, 5, 10, 20)],
}
AT = {'10,000': 4, '50,000': 24, '200,000': 99}

def score(T, kind, p, c):
    f = flags(T, c, kind, p); return len(f & LEAK), len(f & NOT)

if __name__ == '__main__':
    with Pool(4) as pool: TR = pool.map(trace, range(40))
    print("20: leak detectors on a long-running service (true leaks: history, lost, drip; not leaks: cache, sessions, config)")
    print("tuned on seeds 0-9 (at 50,000 requests: found - 2 x false alarms), scored on seeds 10-39\n")
    print(f"{'detector':9s}" + ''.join(f"{'after '+a+' requests':>28s}" for a in AT) + "   settings")
    best = {}
    for kind, grid in GRID.items():
        sc = [np.mean([score(TR[s], kind, p, AT['50,000'])[0] - 2 * score(TR[s], kind, p, AT['50,000'])[1] for s in range(10)]) for p in grid]
        p = grid[int(np.argmax(sc))]; best[kind] = p
        row = f"{kind:9s}"
        for a, c in AT.items():
            r = [score(TR[s], kind, p, c) for s in range(10, 40)]
            row += f"   leaks found {np.mean([x[0] for x in r]):.2f}/3, false {np.mean([x[1] for x in r]):.2f}/3"
        print(row + f"   {p}")
    # first time each true leak is flagged and stays flagged, per detector
    print("\nmedian requests until each true leak is first flagged (held-out seeds):")
    for kind, p in best.items():
        first = {s: [] for s in sorted(LEAK)}
        for sd in range(10, 40):
            for s in LEAK:
                c = next((c for c in range(len(TR[sd])) if s in flags(TR[sd], c, kind, p)), None)
                first[s].append((c + 1) * 2000 if c is not None else float('inf'))
        print(f"  {kind:9s} " + '  '.join(f"{s} {np.median(v):,.0f}" for s, v in first.items()))
