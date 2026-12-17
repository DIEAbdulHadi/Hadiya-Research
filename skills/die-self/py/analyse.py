#!/usr/bin/env python3
"""analyse.py - standard-library mirror of c/analyse (analysis only: no orders, no network).

usage: python3 analyse.py prices.csv [cost_bps] [bars_per_year] [train_bars] [test_bars]
Same rules, walk-forward, costs, luck correction, bootstrap and verdict as the C engine,
so results match it number for number. Dudekula Abdul Hadi, MIT licence.
"""
import math
import sys

WARMUP = 210
MASK = (1 << 64) - 1
SMA_F = [5, 10, 20, 5, 10, 20, 5, 10, 20, 50, 50]
SMA_S = [50, 50, 50, 100, 100, 100, 200, 200, 200, 100, 200]
RSI_LO = [25, 25, 25, 30, 30, 30, 35, 35, 35]
RSI_HI = [50, 60, 70, 50, 60, 70, 50, 60, 70]
REV_K = [1, 1, 1, 2, 2, 2, 5, 5, 5]
REV_T = [0.0, 0.5, 1.0, 0.0, 0.5, 1.0, 0.0, 0.5, 1.0]
NAMES = ["SMA crossover", "RSI reversion", "Short-term reversal"]
NCFG = [11, 9, 9]


def default_config():
    return dict(train=756, test=252, cost=0.001, ppy=252, boot_samples=1000, boot_block=20, seed=12345, n_tried=3)


def positions(p, fam, c):
    n = len(p)
    pos = [0] * n
    if fam == 0:
        a, b, sa, sb = SMA_F[c], SMA_S[c], 0.0, 0.0
        for i in range(n):
            sa += p[i]; sb += p[i]
            if i >= a: sa -= p[i - a]
            if i >= b: sb -= p[i - b]
            if i >= b - 1: pos[i] = 1 if sa / a > sb / b else 0
    elif fam == 1:
        per, g, l, inn = 14, 0.0, 0.0, 0
        for i in range(1, n):
            d = p[i] - p[i - 1]
            up = d if d > 0 else 0.0
            dn = -d if d < 0 else 0.0
            if i <= per:
                g += up / per; l += dn / per
                if i < per: continue
            else:
                g = (g * (per - 1) + up) / per; l = (l * (per - 1) + dn) / per
            rsi = 100.0 if l == 0 else 100.0 - 100.0 / (1.0 + g / l)
            if not inn and rsi < RSI_LO[c]: inn = 1
            elif inn and rsi > RSI_HI[c]: inn = 0
            pos[i] = inn
    elif fam == 2:
        k = REV_K[c]
        for i in range(21, n):
            m = 0.0
            for j in range(i - 20, i): m += p[j + 1] / p[j] - 1.0
            m /= 20
            v = 0.0
            for j in range(i - 20, i):
                x = p[j + 1] / p[j] - 1.0 - m; v += x * x
            v = math.sqrt(v / 19)
            r = p[i] / p[i - k] - 1.0
            pos[i] = 1 if r < -REV_T[c] * v * math.sqrt(k) else 0
    return pos


def mean_sd(x):
    n = len(x)
    m = 0.0
    for v in x: m += v
    m /= n
    s = 0.0
    for v in x: s += (v - m) * (v - m)
    return m, (math.sqrt(s / (n - 1)) if n > 1 else 0.0)


def ann_sharpe(x, ppy):
    if len(x) < 2: return float("nan")
    m, sd = mean_sd(x)
    return m / sd * math.sqrt(ppy) if sd > 0 else 0.0


def ann_return(x, ppy):
    lg = 0.0
    for v in x: lg += math.log1p(v)
    return math.expm1(lg * ppy / len(x))


def max_dd(x):
    eq, peak, dd = 1.0, 1.0, 0.0
    for v in x:
        eq *= 1 + v
        if eq > peak: peak = eq
        if eq / peak - 1 < dd: dd = eq / peak - 1
    return dd


def phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def inv_norm(p):
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    if p < 0.02425:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > 1 - 0.02425:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5; r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def expected_max_normal(n):
    g = 0.5772156649015329
    if n <= 1: return 0.0
    return (1.0 - g) * inv_norm(1.0 - 1.0 / n) + g * inv_norm(1.0 - 1.0 / (n * math.exp(1.0)))


def prob_sharpe(x, mult):
    n = len(x)
    m, sd = mean_sd(x)
    if sd <= 0 or n < 3: return 0.5, 0.5
    s = m / sd
    g3 = g4 = 0.0
    for v in x:
        z = (v - m) / sd; g3 += z * z * z; g4 += z * z * z * z
    g3 /= n; g4 /= n
    inner = (1 - g3 * s + (g4 - 1) / 4 * s * s) / (n - 1)
    se = math.sqrt(inner) if inner > 0 else 0.0
    if not se > 0: se = 1.0 / math.sqrt(n)
    return phi(s / se), phi((s - mult * se) / se)


def run(p, fam, cfg):
    n, m = len(p), len(p) - 1
    if n < WARMUP + cfg["train"] + 30: return None
    pos = [positions(p, fam, k) for k in range(NCFG[fam])]
    r = [p[i + 1] / p[i] - 1.0 for i in range(m)]
    net, bh, act, idx = [], [], [], []
    prev = changes = 0
    t0 = WARMUP
    while t0 + cfg["train"] < m:
        te0 = t0 + cfg["train"]; te1 = min(te0 + cfg["test"], m)
        best, best_s = 0, -1e300
        for k in range(NCFG[fam]):
            pk = pos[k]
            tmp = [pk[j] * r[j] - cfg["cost"] * abs(pk[j] - pk[j - 1]) - r[j] for j in range(t0, te0)]
            s = ann_sharpe(tmp, cfg["ppy"])
            if s > best_s: best_s, best = s, k
        for i in range(te0, te1):
            now = pos[best][i]
            cost = cfg["cost"] * abs(now - prev)
            if now != prev: changes += 1
            v = now * r[i] - cost
            net.append(v); bh.append(r[i]); act.append(v - r[i]); idx.append(i)
            prev = now
        t0 += cfg["test"]
    cnt = len(net)
    if cnt < 60: return None
    ppy = cfg["ppy"]
    o = dict(family=NAMES[fam], oos_n=cnt)
    o["ann_ret"], o["ann_ret_bh"] = ann_return(net, ppy), ann_return(bh, ppy)
    o["sharpe"], o["sharpe_bh"] = ann_sharpe(net, ppy), ann_sharpe(bh, ppy)
    o["max_dd"], o["max_dd_bh"] = max_dd(net), max_dd(bh)
    o["active_ir"] = ann_sharpe(act, ppy)
    o["trades_per_year"] = changes * ppy / cnt
    o["psr"], o["dsr"] = prob_sharpe(act, expected_max_normal(max(cfg["n_tried"], 1)))
    o["half1_ir"] = ann_sharpe(act[:cnt // 2], ppy)
    o["half2_ir"] = ann_sharpe(act[cnt // 2:], ppy)
    up = [act[i] for i in range(cnt) if p[idx[i]] > p[idx[i] - 200]]
    dn = [act[i] for i in range(cnt) if not p[idx[i]] > p[idx[i] - 200]]
    o["up_ir"] = ann_sharpe(up, ppy) if len(up) >= 30 else float("nan")
    o["down_ir"] = ann_sharpe(dn, ppy) if len(dn) >= 30 else float("nan")
    s = cfg["seed"] or 88172645463325252
    B = max(cfg["boot_block"], 1)
    boot = []
    for _ in range(cfg["boot_samples"]):
        tmp = []
        while len(tmp) < cnt:
            s ^= (s << 13) & MASK; s ^= s >> 7; s ^= (s << 17) & MASK
            st = s % cnt
            for j in range(B):
                if len(tmp) >= cnt: break
                tmp.append(act[(st + j) % cnt])
        boot.append(ann_sharpe(tmp, ppy))
    boot.sort()
    if boot:
        o["ci_lo"] = boot[int(0.025 * (len(boot) - 1))]; o["ci_hi"] = boot[int(0.975 * (len(boot) - 1))]
    else:
        o["ci_lo"] = o["ci_hi"] = float("nan")
    if o["dsr"] >= 0.95 and o["ci_lo"] > 0 and o["half1_ir"] > 0 and o["half2_ir"] > 0: o["verdict"] = "REAL EDGE"
    elif o["dsr"] >= 0.80: o["verdict"] = "MAYBE"
    else: o["verdict"] = "LUCK / NO EDGE"
    return o


def load(path):
    out = []
    with open(path) as f:
        for line in f:
            field = line.rsplit(",", 1)[-1].strip()
            try: v = float(field)
            except ValueError: continue
            if v > 0 and math.isfinite(v): out.append(v)
    return out


def fmt(x):
    return "nan" if x != x else "%.2f" % x


def main(argv):
    if len(argv) < 2:
        sys.stderr.write("usage: %s prices.csv [cost_bps] [bars_per_year] [train_bars] [test_bars]\n" % argv[0]); return 2
    try: p = load(argv[1])
    except OSError:
        sys.stderr.write("could not read %s: nothing analysed\n" % argv[1]); return 3
    cfg = default_config()
    if len(argv) > 2: cfg["cost"] = float(argv[2]) / 10000.0
    if len(argv) > 3 and int(argv[3]) > 0: cfg["ppy"] = int(argv[3])
    if len(argv) > 4 and int(argv[4]) > 30: cfg["train"] = int(argv[4])
    if len(argv) > 5 and int(argv[5]) > 0: cfg["test"] = int(argv[5])
    print("%d prices, cost %.1f bps per position change, walk-forward %d/%d bars, %d families compared\n"
          % (len(p), cfg["cost"] * 10000, cfg["train"], cfg["test"], cfg["n_tried"]))
    for f in range(3):
        o = run(p, f, cfg)
        if o is None:
            print("%-20s not enough data (need about %d prices)" % ("", 210 + cfg["train"] + 60)); continue
        print(o["family"])
        print("  out-of-sample bars %d | trades/yr %.1f" % (o["oos_n"], o["trades_per_year"]))
        print("  return/yr %+.2f%% (hold %+.2f%%) | Sharpe %.2f (hold %.2f) | max fall %.1f%% (hold %.1f%%)"
              % (100 * o["ann_ret"], 100 * o["ann_ret_bh"], o["sharpe"], o["sharpe_bh"], 100 * o["max_dd"], 100 * o["max_dd_bh"]))
        print("  edge over holding: %s, 95%% interval [%s, %s] | halves %s / %s | up/down market %s / %s"
              % (fmt(o["active_ir"]), fmt(o["ci_lo"]), fmt(o["ci_hi"]), fmt(o["half1_ir"]), fmt(o["half2_ir"]), fmt(o["up_ir"]), fmt(o["down_ir"])))
        print("  chance the edge is real: %.0f%% (%.0f%% after the luck correction)" % (100 * o["psr"], 100 * o["dsr"]))
        print("  VERDICT: %s\n" % o["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
