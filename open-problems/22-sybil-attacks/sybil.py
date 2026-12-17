"""Open problem 22: Sybil attacks. One attacker makes many identities to win trust in a network of beings.

World: 2,000 honest beings in 20 communities join over 1,000 time steps and befriend others, 95% within
their own community (preferential attachment plus friends of friends). Each friendship carries lived interactions that build up over time. An attacker
runs 1,000 Sybils, densely linked to each other with faked interactions at the honest rate, and wins g
"attack edges" to honest beings. 20 long-standing honest beings are known to be honest (seeds).
Attacks:
  fast        Sybils join near the end; attack edges are new and carry few interactions
  late links  Sybils join early and wait; attack edges come near the end, with honest-like interactions
  patient     Sybils join early; attack edges are spread over the whole run, with honest-like interactions
  patient early  the hardest: Sybils join early and win their attack edges as soon as they join, so those
              ties are as old and as lived as honest ones (added after the first results)
Rankers (each gives a score; honest should score higher; measured by AUC on all non-seed beings):
  age         older identities first
  sybilrank   trust from the seeds by early-stopped random walk, divided by degree (Cao et al., NSDI 2012)
  wsybilrank  the same, with edges weighted by lived interactions
  sybilscar   local rule-based propagation from both honest and Sybil labels (Wang et al. 2018); it is also
              given 20 known Sybils, which the others do not get
  sybilscar-h the same with honest labels only (the same information as the others)
  hadiya+s    (22b) hers, also told the 20 known Sybils: distrust flows from them through the same lived ties
  hadiya      trust flows only through lived time together: an edge's weight is its interactions times how
              long the two have known each other (saturating with a half-life), and a being's own trust is
              capped by how long it has lived among others
"""
import sys, math
import numpy as np
import scipy.sparse as sp
from multiprocessing import Pool
NH, NS, T = 2000, 1000, 1000

def pa_graph(rng, ids, join, m, closure, ncomm=1, inside=1.0):
    """preferential attachment in communities: with probability `inside` a new tie stays in one's own community"""
    edges = []; comm = {i: int(rng.integers(ncomm)) for i in ids}
    deg = {c: [] for c in range(ncomm)}; seen = {c: [] for c in range(ncomm)}; alll = []
    order = sorted(ids, key=lambda i: join[i])
    for k, v in enumerate(order):
        c = comm[v]; targets = set(); tries = 0
        while len(targets) < min(m, k) and tries < 50:
            tries += 1
            pool = (deg[c] or seen[c]) if rng.random() < inside and seen[c] else alll
            if not pool: break
            targets.add(pool[rng.integers(len(pool))])
        for u in targets: edges.append((u, v, join[v])); deg[comm[u]].append(u); deg[c].append(v); alll += [u, v]
        seen[c].append(v)
        if not alll: alll.append(v)
    nb = {}
    for u, v, t in edges: nb.setdefault(u, []).append(v); nb.setdefault(v, []).append(u)
    for _ in range(closure):                                 # friends of friends, later in time
        a = order[rng.integers(len(order))]
        if a not in nb: continue
        b = nb[a][rng.integers(len(nb[a]))]; c = nb[b][rng.integers(len(nb[b]))]
        if c != a: edges.append((a, c, max(join[a], join[c]) + rng.uniform(0, T - max(join[a], join[c]))))
    return edges

def build(seed, attack, g):
    rng = np.random.default_rng(seed)
    n = NH + NS; join = np.zeros(n)
    join[:NH] = rng.uniform(0, 900, NH)
    if attack == 'fast': join[NH:] = rng.uniform(900, 990, NS)
    else: join[NH:] = rng.uniform(0, 300 if attack == 'late links' else 600, NS)
    E = pa_graph(rng, list(range(NH)), join, 5, 2000, ncomm=20, inside=0.95)
    E += pa_graph(rng, list(range(NH, n)), join, 8, 3000)
    honest_rate = rng.gamma(2.0, 0.025, len(E))             # interactions per step per friendship
    rates = list(honest_rate)
    # Sybils fake interactions with each other at the honest rate (faking more only makes them stand out)
    for _ in range(g):
        h = int(rng.integers(NH)); s = NH + int(rng.integers(NS))
        if attack == 'fast': t = rng.uniform(950, T); r = rng.gamma(2.0, 0.025) * 0.2
        elif attack == 'late links': t = rng.uniform(900, T); r = rng.gamma(2.0, 0.025)
        elif attack == 'patient early': t = max(join[h], join[s]) + rng.uniform(0, 20); r = rng.gamma(2.0, 0.025)
        else: t = rng.uniform(max(100, join[h], join[s]), T); r = rng.gamma(2.0, 0.025)
        E.append((h, s, max(t, join[h], join[s]))); rates.append(r)
    u = np.array([e[0] for e in E]); v = np.array([e[1] for e in E]); te = np.array([e[2] for e in E])
    age = np.maximum(0, T - te); inter = rng.poisson(np.array(rates) * age) + 1
    seeds = rng.choice(np.where(join[:NH] < 500)[0], 20, replace=False)
    sybil_seeds = NH + rng.choice(NS, 20, replace=False)
    return n, u, v, age, inter, join, seeds, sybil_seeds

def adj(n, u, v, w):
    A = sp.coo_matrix((np.r_[w, w], (np.r_[u, v], np.r_[v, u])), shape=(n, n)).tocsr(); A.sum_duplicates(); return A

def rank_walk(A, seeds, n, iters=None):
    d = np.asarray(A.sum(1)).ravel(); d[d == 0] = 1
    t = np.zeros(n); t[seeds] = n / len(seeds)
    for _ in range(iters or int(math.ceil(math.log2(n)))): t = A @ (t / d)
    return t / d

def scores(world, ranker, p):
    n, u, v, age, inter, join, seeds, sseeds = world
    if ranker == 'age': return -join
    if ranker == 'sybilrank': return rank_walk(adj(n, u, v, np.ones(len(u))), seeds, n)
    if ranker == 'wsybilrank': return rank_walk(adj(n, u, v, inter.astype(float)), seeds, n)
    if ranker in ('sybilscar', 'sybilscar-h'):
        A = adj(n, u, v, np.ones(len(u))); d = np.asarray(A.sum(1)).ravel()
        prior = np.zeros(n); prior[seeds] = p['theta']
        if ranker == 'sybilscar': prior[sseeds] = -p['theta']
        r = prior.copy(); h = p['w'] / max(1.0, d.mean())
        for _ in range(20): r = np.clip(prior + 2 * h * (A @ r), -0.5, 0.5)
        return r
    if ranker in ('hadiya', 'hadiya+s'):
        w = inter * (1 - 2 ** (-age / p['H']))
        A = adj(n, u, v, w)
        s = rank_walk(A, seeds, n, p.get('iters'))
        if ranker == 'hadiya+s':          # 22b: distrust also flows, through the same lived ties, from known Sybils
            s = s - p['lam'] * rank_walk(A, sseeds, n, p.get('iters'))
        lived = 1 - 2 ** (-np.maximum(0, T - join) / p['H2'])
        return s * lived

def auc(score, n, seeds, sseeds):
    mask = np.ones(n, bool); mask[seeds] = False; mask[sseeds] = False
    y = np.r_[np.ones(NH), np.zeros(n - NH)][mask]; s = score[mask] + 1e-12 * np.random.default_rng(0).random(mask.sum())
    order = np.argsort(s); rk = np.empty(len(s)); rk[order] = np.arange(1, len(s) + 1)
    pos = y == 1; return (rk[pos].sum() - pos.sum() * (pos.sum() + 1) / 2) / (pos.sum() * (~pos).sum())

ATTACKS = [('fast', 1000), ('fast', 5000), ('late links', 1000), ('late links', 5000), ('patient', 1000), ('patient', 5000),
           ('patient early', 1000), ('patient early', 5000)]
GRIDS = {
    'age': [{}], 'sybilrank': [{}], 'wsybilrank': [{}],
    'sybilscar': [dict(theta=th, w=w) for th in (0.02, 0.05, 0.1, 0.4) for w in (0.05, 0.1, 0.2, 0.5, 0.9)],
    'sybilscar-h': [dict(theta=th, w=w) for th in (0.02, 0.05, 0.1, 0.4) for w in (0.05, 0.1, 0.2, 0.5, 0.9)],
    'hadiya': [dict(H=H, H2=H2) for H in (25, 100, 400, 1600, 6400) for H2 in (5, 10, 25, 100, 400, 1e9)],
    'hadiya+s': [dict(H=H, H2=10, lam=l) for H in (400, 6400) for l in (0.1, 0.3, 1, 3, 10, 30, 100, 300)],
}
def job(a):
    sd, at, g = a; W = build(sd, at, g); out = {}
    for r, grid in GRIDS.items():
        for i, p in enumerate(grid): out[(r, i)] = auc(scores(W, r, p), W[0], W[6], W[7])
    return sd, at, g, out

if __name__ == '__main__':
    with Pool(4) as pool: res = pool.map(job, [(sd, at, g) for sd in range(40) for at, g in ATTACKS])
    R = {(sd, at, g): o for sd, at, g, o in res}
    best = {}
    for r, grid in GRIDS.items():
        best[r] = max(range(len(grid)), key=lambda i: np.mean([R[(sd, at, g)][(r, i)] for sd in range(10) for at, g in ATTACKS]))
    print("22: Sybil attacks (AUC: chance that an honest being is ranked above a Sybil; 1.0 is perfect, 0.5 is a coin)")
    print("2,000 honest beings, 1,000 Sybils, 20 honest seeds; tuned on seeds 0-9 over all attacks, scored on seeds 10-39\n")
    print(f"{'ranker':11s}" + ''.join(f"{at+' g='+str(g):>22s}" for at, g in ATTACKS) + "   settings")
    for r, grid in GRIDS.items():
        print(f"{r:11s}" + ''.join(f"{np.mean([R[(sd, at, g)][(r, best[r])] for sd in range(10, 40)]):22.3f}" for at, g in ATTACKS) + f"   {grid[best[r]]}")
    print()
    for at, g in ATTACKS:
        h = np.array([R[(sd, at, g)][('hadiya', best['hadiya'])] for sd in range(10, 40)])
        riv = max([r for r in GRIDS if r not in ('hadiya', 'sybilscar', 'hadiya+s')], key=lambda r: np.mean([R[(sd, at, g)][(r, best[r])] for sd in range(10, 40)]))
        d = h - np.array([R[(sd, at, g)][(riv, best[riv])] for sd in range(10, 40)])
        d2 = h - np.array([R[(sd, at, g)][('sybilscar', best['sybilscar'])] for sd in range(10, 40)])
        hs = np.array([R[(sd, at, g)][('hadiya+s', best['hadiya+s'])] for sd in range(10, 40)])
        d3 = hs - np.array([R[(sd, at, g)][('sybilscar', best['sybilscar'])] for sd in range(10, 40)])
        print(f"  {at+' g='+str(g):18s} hadiya+s - sybilscar (both told 20 Sybils): {d3.mean():+.3f} (se {d3.std(ddof=1)/math.sqrt(len(d3)):.3f})")
        print(f"  {at+' g='+str(g):18s} hadiya - best rival with the same information ({riv}): {d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(len(d)):.3f});"
              f"  - sybilscar with 20 known Sybils: {d2.mean():+.3f} (se {d2.std(ddof=1)/math.sqrt(len(d2)):.3f})")
