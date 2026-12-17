"""Run each lock program 30 times (1,000 iterations each) and ask each method whether it can deadlock.
  stress     did this run actually hang? (timeout)
  tsan       ThreadSanitizer's lock-order-inversion report (detect_deadlocks=1), a real tool run
  lockdep    any cycle in the graph of lock orders seen in one run's log (Linux lockdep style)
  goodlock   a cycle whose edges come from different threads and share no guard lock (Havelund 2000;
             Bensalem and Havelund 2005)
  hadiya     goodlock, and the orders in the cycle must have been lived in overlapping stretches of her
             lived clock: an order she last lived before the other was first lived cannot meet it (v1)
  hadiya2    goodlock, and the orders must belong to the same shared phase: a moment every thread lived
             together (a barrier) separates before from after. This is the known happens-before idea (v2)
Real deadlocks: real2, real3. Safe: gated, phased."""
import subprocess, itertools, os, sys
from multiprocessing import Pool
B = sys.argv[1] if len(sys.argv) > 1 else '.'
PROGS = ['real2', 'gated', 'phased', 'real3']; ITERS = '4000'

def edges(log):
    E = {}                     # (a, b, thread, guards, phase) -> [first, last]
    phase = {}
    for line in log.split('\n'):
        w = line.split()
        if len(w) != 4: continue
        th, l, held, t = int(w[0]), int(w[1]), int(w[2]), int(w[3])
        if l == -1: phase[th] = phase.get(th, 0) + 1; continue
        hs = [h for h in range(4) if held >> h & 1]
        for h in hs:
            key = (h, l, th, frozenset(set(hs) - {h}), phase.get(th, 0))
            if key in E: E[key][1] = t
            else: E[key] = [t, t]
    return E

def cycles(E, kind):
    keys = list(E)
    for n in (2, 3):
        for combo in itertools.permutations(keys, n):
            if any(combo[i][1] != combo[(i + 1) % n][0] for i in range(n)): continue
            if kind == 'lockdep': return True
            if len({c[2] for c in combo}) < n: continue
            if any(combo[i][3] & combo[j][3] for i in range(n) for j in range(i + 1, n)): continue
            if kind == 'goodlock': return True
            if kind == 'hadiya':
                lo = max(E[c][0] for c in combo); hi = min(E[c][1] for c in combo)
                if lo <= hi: return True            # v1: all orders lived in overlapping stretches of her clock
            if kind == 'hadiya2' and len({c[4] for c in combo}) == 1: return True   # v2: same shared phase
    return False

def one(a):
    prog, seed = a
    try: hang = subprocess.run([f'{B}/locks', prog, ITERS, str(seed)], capture_output=True, timeout=3).returncode != 0
    except subprocess.TimeoutExpired: hang = True
    # the log goes straight to a file, so a run that hangs and is killed keeps every line it wrote
    path = f'/tmp/locklog_{prog}_{seed}.txt'
    with open(path, 'w') as fh:
        try: subprocess.run([f'{B}/locks', prog, ITERS, str(seed), 'log'], stdout=fh, timeout=3)
        except subprocess.TimeoutExpired: pass
    log = open(path).read(); os.remove(path)
    E = edges(log)
    env = dict(os.environ, TSAN_OPTIONS='detect_deadlocks=1 halt_on_error=0 exitcode=0')
    try: ts = 'lock-order-inversion' in subprocess.run([f'{B}/locks_tsan', prog, ITERS, str(seed)], capture_output=True, text=True, timeout=30, env=env).stderr
    except subprocess.TimeoutExpired as e: ts = 'lock-order-inversion' in (e.stderr or b'').decode()
    return prog, seed, dict(stress=hang, tsan=ts, lockdep=cycles(E, 'lockdep'), goodlock=cycles(E, 'goodlock'), hadiya=cycles(E, 'hadiya'), hadiya2=cycles(E, 'hadiya2'))

if __name__ == '__main__':
    with Pool(4) as pool: res = pool.map(one, [(p, s) for p in PROGS for s in range(1, 31)])
    print("25: predicting deadlocks (share of 30 runs of 4,000 iterations in which each method says the program can deadlock)")
    print("real deadlocks: real2, real3 (want 1.00); safe: gated, phased (want 0.00)\n")
    print(f"{'method':9s}" + ''.join(f"{p:>9s}" for p in PROGS))
    for m in ('stress', 'tsan', 'lockdep', 'goodlock', 'hadiya', 'hadiya2'):
        print(f"{m:9s}" + ''.join(f"{sum(r[m] for p2, s, r in res if p2 == p) / 30:9.2f}" for p in PROGS))
