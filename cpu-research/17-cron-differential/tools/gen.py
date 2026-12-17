# Generate cron expressions (5 fields) with start times, and the next 3 run times from a reference that follows
# Vixie cron / cronie semantics: minute hour day-of-month month day-of-week; lists, ranges, steps on * and ranges,
# month and weekday names, weekday 0-7 (0 and 7 are Sunday); when both day fields are restricted the day matches
# if EITHER matches, otherwise both must match. Times are UTC; "next" means strictly after the start.
# Categories: "plain" (all implementations should agree), "star-step-day" (a day field like */2, where Vixie's
# rule that a field starting with * is unrestricted gives a different answer from most libraries), "never" (no run
# in 30 years), "invalid" (out of range, reversed range, zero step: should be refused).
# Usage: gen.py OUTFILE COUNT SEED
import sys, random, json, datetime as dt
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed)
LIM = {"min": (0, 59), "hour": (0, 23), "dom": (1, 31), "mon": (1, 12), "dow": (0, 7)}
MON = "jan feb mar apr may jun jul aug sep oct nov dec".split(); DOW = "sun mon tue wed thu fri sat".split()
def item(f):
    lo, hi = LIM[f]; hi2 = 6 if f == "dow" else hi
    k = R.random()
    def num():
        v = R.randint(lo, hi)
        if f == "mon" and R.random() < 0.25: return MON[v - 1].capitalize() if R.random() < 0.3 else MON[v - 1]
        if f == "dow" and v <= 6 and R.random() < 0.25: return DOW[v].upper() if R.random() < 0.3 else DOW[v]
        return str(v)
    if k < 0.35: return num()
    if k < 0.6:
        a, b = sorted(R.sample(range(lo, hi + 1), 2)) if hi > lo else (lo, hi)
        if f == "mon" and R.random() < 0.2: return f"{MON[a-1]}-{MON[b-1]}"
        return f"{a}-{b}" + (f"/{R.randint(1, max(1, b - a + 2))}" if R.random() < 0.35 else "")
    if k < 0.8: return f"*/{R.randint(1, hi - lo + 2)}"
    return "*"
def field(f):
    n = 1 if R.random() < 0.7 else R.randint(2, 3)
    its = [item(f) for _ in range(n)]
    if "*" in its and n > 1: its = [i for i in its if i != "*"] or ["*"]
    return ",".join(its)
def expand(f, s):
    lo, hi = LIM[f]; names = {n: i + 1 for i, n in enumerate(MON)} if f == "mon" else ({n: i for i, n in enumerate(DOW)} if f == "dow" else {})
    def val(x):
        x = x.lower()
        if x in names: return names[x]
        if not x.isdigit(): raise ValueError(x)
        v = int(x)
        if not lo <= v <= hi: raise ValueError(x)
        return v
    vals = set()
    for it in s.split(","):
        step = 1
        if "/" in it:
            it, st = it.split("/"); step = int(st)
            if step < 1: raise ValueError("step")
        if it == "*": a, b = lo, hi
        elif "-" in it: a, b = map(val, it.split("-"))
        else:
            a = b = val(it)
            if step != 1: raise ValueError("a/s")
        if a > b: raise ValueError("reversed")
        vals.update(range(a, b + 1, step))
    if f == "dow" and 7 in vals: vals.discard(7); vals.add(0)
    return vals
def nexts(e, start, n=3):
    fs = e.split(); m, h, dom, mon, dow = (expand(k, v) for k, v in zip(["min", "hour", "dom", "mon", "dow"], fs))
    domstar, dowstar = fs[2].startswith("*"), fs[4].startswith("*")
    times = sorted(dt.time(a, b) for a in h for b in m); res = []
    d = start.date()
    for _ in range(366 * 30):
        if d.month in mon:
            dm, wm = d.day in dom, (d.isoweekday() % 7) in dow
            if (dm and wm) if (domstar or dowstar) else (dm or wm):
                for t in times:
                    x = dt.datetime.combine(d, t)
                    if x > start:
                        res.append(x)
                        if len(res) == n: return res
        d += dt.timedelta(days=1)
    return res
recs = []
while len(recs) < count:
    fs = {f: field(f) for f in LIM}
    if R.random() < 0.08:  # invalid on purpose
        f = R.choice(list(LIM)); lo, hi = LIM[f]
        fs[f] = R.choice([str(hi + R.randint(1, 5)), f"{hi}-{lo}" if hi > lo + 1 else str(hi + 1), "*/0", f"{lo}-{hi}/0", "-1" if lo == 0 else "0"])
    e = " ".join(fs[f] for f in ["min", "hour", "dom", "mon", "dow"])
    start = dt.datetime(2024, 1, 1) + dt.timedelta(minutes=R.randint(0, 6 * 366 * 1440))
    if R.random() < 0.2: start += dt.timedelta(seconds=30)
    try: exp = nexts(e, start)
    except ValueError: recs.append({"e": e, "start": start.isoformat() + "Z", "cat": "invalid"}); continue
    star = any(fs[k].startswith("*/") or ("," in fs[k] and fs[k].startswith("*")) for k in ["dom", "dow"]) and fs["dom"] != "*" and fs["dow"] != "*"
    cat = "never" if len(exp) < 3 else ("star-step-day" if star else "plain")
    recs.append({"e": e, "start": start.isoformat() + "Z", "cat": cat, "next": [x.isoformat() + "Z" for x in exp]})
with open(out, "w") as f:
    for r in recs: f.write(json.dumps(r) + "\n")
