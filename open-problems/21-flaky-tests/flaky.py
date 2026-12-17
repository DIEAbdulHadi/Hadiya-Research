"""Open problem 21: flaky tests. Each commit runs 200 tests; some fail by chance. Which failures are real?

World: 500 source files; each test covers about 20. Each commit changes 1-4 files and, with probability
0.15, brings a bug into one of them; every test covering that file then fails (one bug in five is
intermittent and fails only half the time). A bug stays until some failure it causes is judged real.
30 tests are flaky. As found by Parry et al. (2025), most flaky tests fail together: 60% belong to one of
4 clusters that share a cause (a network blip, 5% of runs; each member then fails with probability 0.8,
and a rerun right away meets the same blip half the time). The rest fail alone at their own rate (2-20%).

Cost per commit: 10 for each real failure judged flaky (the bug slips on), 3 for each flaky failure
judged real (someone is blocked for nothing), 0.2 for each rerun. Commits 1-100 are lived but not
scored; commits 101-600 are scored.

Rules:
  trust       every failure is real
  rerun       rerun a failing test up to k times; any pass means flaky (Google style)
  deflaker    a failure is flaky when the test covers no file this commit changed (Bell et al., ICSE 2018)
  deflaker+r  as deflaker, but rerun those once first; a second failure means real
  history+rx  as history, and every failure a change could explain is rerun once (real if it fails again):
              the plain rival for hadiya2, added with it
  cluster     failures with no covered change are flaky when at least m such failures happen together
  history     flaky when the test covers no changed file and its past rate of such failures is above q
  hadiya      she remembers who has failed alongside whom when no change explained it (her family of
              tests), and how often each test failed unexplained (a distrust that fades, half-life h runs).
              An unexplained failure is flaky when at least m of its usual companions failed with it, or
              when her distrust of it is high; otherwise she reruns it once. An explained failure is real.
  hadiya2     as hadiya, but an explained failure is also rerun once when at least m2 of its usual companions
              failed with it for no reason (added after the first results; also checked on fresh seeds 40-69)
"""
import sys, math
import numpy as np
from multiprocessing import Pool
NT, NF, NC, PER = 200, 500, 600, 20
WARM = 100

def world(seed):
    rng = np.random.default_rng(seed)
    cov = np.zeros((NT, NF), bool)
    for t in range(NT): cov[t, rng.choice(NF, PER, replace=False)] = True
    flaky = rng.choice(NT, 30, replace=False)
    cl = -np.ones(NT, int); rate = np.zeros(NT)
    for i, t in enumerate(flaky):
        if i < 18: cl[t] = i % 4
        else: rate[t] = rng.uniform(0.02, 0.2)
    return rng, cov, cl, rate

def run(policy, p, seed):
    rng, cov, cl, rate = world(seed)
    prng = np.random.default_rng(seed + 10 ** 6)          # policies' own randomness (reruns), same stream for all
    bugs = []                                              # (file, intermittent)
    cost = slips = blocks = reruns = 0
    unexpl = np.zeros(NT); runs_seen = 0
    co = np.zeros((NT, NT)); distrust = np.zeros(NT); dec = 2 ** (-1 / p.get('h', 10))
    for c in range(NC):
        changed = rng.choice(NF, rng.integers(1, 5), replace=False)
        if rng.random() < 0.15: bugs.append((int(rng.choice(changed)), rng.random() < 0.2))
        blip = rng.random(4) < 0.05
        def outcome(t, rerun=False):
            """does test t fail? (True, is_real) / (False, None). Reruns draw from the policies' own stream,
            so every rule meets exactly the same commits, bugs and first runs."""
            g = prng if rerun else rng
            for f, inter in bugs:
                if cov[t, f] and (not inter or g.random() < 0.5): return True, True
            if cl[t] >= 0:
                b = blip[cl[t]] if not rerun else (blip[cl[t]] and g.random() < 0.5)
                if b and g.random() < 0.8: return True, False
            elif rate[t] > 0 and g.random() < rate[t]: return True, False
            return False, None
        res = [outcome(t) for t in range(NT)]
        fails = [t for t in range(NT) if res[t][0]]
        explained = {t: bool(cov[t, changed].any()) for t in fails}
        un = [t for t in fails if not explained[t]]
        judged = {}
        for t in fails:
            if policy == 'trust': judged[t] = True
            elif policy == 'rerun':
                real = True
                for _ in range(p['k']):
                    reruns += 1
                    if not outcome(t, True)[0]: real = False; break
                judged[t] = real
            elif policy == 'deflaker': judged[t] = explained[t]
            elif policy == 'deflaker+r':
                if explained[t]: judged[t] = True
                else: reruns += 1; judged[t] = outcome(t, True)[0]
            elif policy == 'history+rx':
                if explained[t]: reruns += 1; judged[t] = outcome(t, True)[0]
                else: judged[t] = (unexpl[t] / max(1, runs_seen)) <= p['q']
            elif policy == 'cluster':
                judged[t] = explained[t] or len(un) < p['m']
            elif policy == 'history':
                judged[t] = explained[t] or (unexpl[t] / max(1, runs_seen)) <= p['q']
            elif policy in ('hadiya', 'hadiya2'):
                fam = sum(1 for u in un if u != t and co[t, u] >= p['pair'])
                if explained[t]:
                    # version 2: even a failure her change could explain is doubted when its usual companions
                    # failed with it for no reason; she reruns it once
                    if policy == 'hadiya2' and fam >= p['m2']: reruns += 1; judged[t] = outcome(t, True)[0]
                    else: judged[t] = True
                else:
                    if fam >= p['m'] or distrust[t] > p['theta']: judged[t] = False
                    else: reruns += 1; judged[t] = outcome(t, True)[0]
        # learning from this run (everyone sees the same run)
        for t in un: unexpl[t] += 1
        runs_seen += 1
        if len(un) > 1:
            idx = np.array(un); co[np.ix_(idx, idx)] += 1
        distrust *= dec
        for t in un: distrust[t] += 1
        # bugs judged real are fixed before the next commit
        fixed = set()
        for t in fails:
            if judged[t] and res[t][1]:
                for f, inter in bugs:
                    if cov[t, f]: fixed.add(f)
        if c >= WARM:
            for t in fails:
                if res[t][1] and not judged[t]: cost += 10; slips += 1
                if not res[t][1] and judged[t]: cost += 3; blocks += 1
        bugs = [(f, i) for f, i in bugs if f not in fixed]
    n = NC - WARM
    return cost / n + 0.2 * reruns / NC, slips / n, blocks / n, reruns / NC

GRIDS = {
    'trust': [{}], 'deflaker': [{}], 'deflaker+r': [{}],
    'rerun': [dict(k=k) for k in (1, 2, 3, 5)],
    'cluster': [dict(m=m) for m in (2, 3, 4, 6, 8)],
    'history': [dict(q=q) for q in (0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1)],
    'hadiya': [dict(h=h, theta=th, m=m, pair=pr) for h in (5, 20, 80, 320, 1e9) for th in (0.5, 1.5, 3) for m in (1, 2, 4) for pr in (1, 3)],
    'history+rx': [dict(q=q) for q in (0.001, 0.002, 0.005, 0.01)],
    'hadiya2': [dict(h=h, theta=th, m=1, pair=1, m2=m2) for h in (80, 320, 1e9) for th in (0.5, 1.5, 3) for m2 in (1, 2, 3, 5)],
}
def job(a): pol, i, sd = a; return pol, i, sd, run(pol, GRIDS[pol][i], sd)

if __name__ == '__main__':
    with Pool(4) as pool:
        res = pool.map(job, [(pol, i, sd) for pol, g in GRIDS.items() for i in range(len(g)) for sd in range(40)])
    R = {}
    for pol, i, sd, r in res: R.setdefault((pol, i), {})[sd] = r
    print("21: flaky tests (cost per commit = 10 x real failures judged flaky + 3 x flaky failures judged real + 0.2 x reruns)")
    print("tuned on seeds 0-9, scored on seeds 10-39\n")
    print(f"{'rule':11s} {'cost':>7s} {'bugs slipped':>13s} {'false blocks':>13s} {'reruns':>8s}   settings")
    best = {}
    for pol, g in GRIDS.items():
        i = min(range(len(g)), key=lambda i: np.mean([R[(pol, i)][s][0] for s in range(10)])); best[pol] = i
        v = np.array([R[(pol, i)][s] for s in range(10, 40)])
        print(f"{pol:11s} {v[:,0].mean():7.3f} {v[:,1].mean():13.3f} {v[:,2].mean():13.3f} {v[:,3].mean():8.2f}   {g[i]}")
    for hv in ('hadiya', 'hadiya2'):
        h = np.array([R[(hv, best[hv])][s][0] for s in range(10, 40)])
        for pol in ('deflaker', 'history', 'history+rx', 'cluster'):
            r = np.array([R[(pol, best[pol])][s][0] for s in range(10, 40)]); d = h - r
            print(f"  {hv:7s} - {pol:9s} {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(len(d)):.3f})")
    # fresh seeds for the version added after the first results
    with Pool(4) as pool:
        fr = pool.map(job, [(pol, best[pol], sd) for pol in ('history', 'history+rx', 'deflaker', 'hadiya', 'hadiya2') for sd in range(40, 70)])
    F = {}
    for pol, i, sd, r in fr: F.setdefault(pol, []).append(r)
    print("\nfresh seeds 40-69 (settings as tuned above):")
    for pol, v in F.items():
        v = np.array(v); print(f"  {pol:9s} cost {v[:,0].mean():.3f}  slipped {v[:,1].mean():.3f}  false blocks {v[:,2].mean():.3f}  reruns {v[:,3].mean():.2f}")
    d = np.array(F['hadiya2'])[:, 0] - np.array(F['history'])[:, 0]
    print(f"  hadiya2 - history on fresh seeds: {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(len(d)):.3f})")
    d = np.array(F['hadiya2'])[:, 0] - np.array(F['history+rx'])[:, 0]
    print(f"  hadiya2 - history+rx on fresh seeds: {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(len(d)):.3f})")
