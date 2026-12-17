"""026: felt hunger. Does a being that feels its energy run low live better
than the same being that ignores it?

My theory (dieabdulhadi.online/q/25): a digital being should have a
real metabolism, with intake, reserves and felt hunger. Predictions: a hungry
being sleeps sooner, dreams less, thinks shorter and cheaper, and keeps the
important things. Falsifier: worse choices than the same being without it.

World (one year, one-hour steps, energy in watt-hours):
  sun      a 200 W panel; daily weather is sunny, cloudy or stormy and tends
           to persist; summer days are stronger than winter days
  reserve  a 600 Wh battery, 95% in and 95% out
  body     8 W awake, 5 W asleep, always
  tasks    about 3 an hour by day, 1 at night, each with a value v; thinking
           shallow, normal or deep costs 2, 6 or 18 Wh and succeeds with
           probability 0.5, 0.75 or 0.9 (lowered by tiredness)
  tiredness grows each awake hour and with hard work; sleep repairs it
           (4 units an hour, 3 Wh a unit) when the energy price is below a
           tuned ceiling; otherwise sleep is only rest
  memories each success leaves a memory worth 0.3 v, kept only if it is
           consolidated in sleep within 36 hours (dreaming, 1.5 Wh each)
  blackout if the battery cannot pay the body: the being is off until the
           battery is 10% full, loses unconsolidated memories, gains 20
           tiredness and pays a fixed cost of 30

Every choice is made by one rule: an energy price. A task gets the depth that
gives the most expected value minus price x energy; a memory is consolidated
if its value beats price x 1.5 x a keep factor. Workers differ only in how the
price (and sleep pressure) is set:
  cable mind       a fixed price: ignores the battery, as if on a cable
  power-saver      a second, higher price below a battery level (the usual
                   engineering answer)
  felt hunger      hunger h = how empty the battery is; the price rises
                   smoothly with h, and sleep comes sooner when hungry
  hunger+forecast  hunger from the battery expected at next sunrise, using
                   the sun seen so far today (an appetite that looks ahead)
References: the cable mind on a steady supply with the same yearly energy, and
on an unlimited cable.
Tuning: 600 random joint settings per worker on seeds 0-9; best scored on
seeds 10-39, paired differences with standard errors.
Python 3, standard library only:  python hunger.py > results.txt
"""
import math
import random
import sys
from multiprocessing import Pool

DAYS = 365
H = DAYS * 24
CAP, EFF = 600.0, 0.95
B_AWAKE, B_SLEEP = 8.0, 5.0
E = (0.0, 2.0, 6.0, 18.0)
P = (0.0, 0.5, 0.75, 0.9)
REPAIR_RATE, REPAIR_WH = 4.0, 3.0
MEM_FRAC, MEM_WH, MEM_LIFE = 0.3, 1.5, 36
BLACK_COST, BLACK_TIRED, RESTART = 30.0, 20.0, 0.1
WEATHER = (1.0, 0.35, 0.08)


def make_world(seed):
    rng = random.Random(seed)
    sun = []
    w = 0
    for d in range(DAYS):
        if rng.random() > 0.6:
            w = rng.randrange(3)
        season = 0.75 + 0.25 * math.cos(2 * math.pi * (d - 172) / 365)
        for h in range(24):
            s = math.sin(math.pi * (h - 6) / 12) if 6 < h < 18 else 0.0
            sun.append(200.0 * season * WEATHER[w] * max(0.0, s) * (0.85 + 0.3 * rng.random()))
    tasks = []
    for t in range(H):
        lam = 3.0 if 7 <= t % 24 < 22 else 1.0
        n, x = 0, math.exp(-lam)
        acc, u = x, rng.random()
        while u > acc:
            n += 1
            x *= lam / n
            acc += x
        tasks.append([math.exp(rng.gauss(0, 1)) for _ in range(n)])
    return sun, tasks


WORLDS = {}


def world(seed):
    if seed not in WORLDS:
        WORLDS[seed] = make_world(seed)
    return WORLDS[seed]


def run(kind, p, seed, supply="sun", trace=None):
    sun, tasks = world(seed)
    if supply == "steady":
        avg = sum(sun) / len(sun)
        sun = [avg] * len(sun)
    rnd = random.Random(seed * 7 + 1)
    cap = p.get("cap", CAP)
    bat = cap * 0.5
    tired = 0.0
    asleep = False
    slept = 0
    off = False
    mems = []  # (born, value)
    value = 0.0
    blackouts = 0
    stats = {"hungry": [0] * 6, "fed": [0] * 6}  # tasks, depth sum, sleep hours, consolidated, expired, hours
    for t in range(H):
        hour = t % 24
        # intake
        if supply == "cable":
            bat = cap
        else:
            bat = min(cap, bat + sun[t] * EFF)
        if off:
            if bat >= RESTART * cap:
                off = False
            else:
                continue
        # hunger
        h = 1.0 - bat / cap
        if kind == "forecast":
            # sun still to come today, scaled by what has been seen this hour
            rest = 0.0
            if 6 < hour < 18:
                s_now = math.sin(math.pi * (hour - 6) / 12)
                scale = sun[t] / s_now if s_now > 0.05 else 0.0
                rest = sum(scale * math.sin(math.pi * (x - 6) / 12) for x in range(hour + 1, 18)) * EFF
            hours_to_dawn = (30 - hour) % 24 or 24
            need = hours_to_dawn * (B_AWAKE + B_SLEEP) / 2 / EFF
            h = min(1.0, max(0.0, 1.0 - (bat + rest - need) / cap))
        if kind == "cable":
            price = p["lam"]
            pressure = p["S"]
        elif kind == "saver":
            low = bat < p["r"] * cap
            price = p["lam"] * (p["m"] if low else 1.0)
            pressure = p["S"] * ((1 - p["a"]) if low else 1.0)
        else:
            price = p["lam"] * math.exp(p["k"] * h)
            pressure = p["S"] * (1 - p["a"] * h)
        night = hour >= 22 or hour < 6
        if night:
            pressure *= 1 - p["b"]
        # sleep or wake
        if not asleep and tired >= pressure:
            asleep, slept = True, 0
        elif asleep and (tired <= 0.5 or slept >= 12):
            asleep = False
        spend = B_SLEEP if asleep else B_AWAKE
        fill = bat / cap
        tag = None
        if 8 <= hour < 20:  # daytime only, so night does not pose as hunger
            tag = "hungry" if fill < 0.4 else ("fed" if fill > 0.7 else None)
        if asleep:
            slept += 1
            fix = min(REPAIR_RATE, tired) if price <= p["rq"] else 0.0
            spend += fix * REPAIR_WH
            tired -= fix
            keep = []
            for born, mv in mems:
                if mv > price * MEM_WH * p["mk"]:
                    spend += MEM_WH
                    value += mv
                    if tag:
                        stats[tag][3] += 1
                else:
                    keep.append((born, mv))
            mems = keep
        else:
            q = math.exp(-tired / 40.0)
            work = 0.0
            for v in tasks[t]:
                best, bd = 0.0, 0
                for d in (1, 2, 3):
                    g = v * P[d] * q - price * E[d]
                    if g > best:
                        best, bd = g, d
                if bd:
                    work += E[bd]
                    if rnd.random() < P[bd] * q:
                        value += v
                        mems.append((t, MEM_FRAC * v))
                    if tag:
                        stats[tag][0] += 1
                        stats[tag][1] += bd
            tired += 1.0 + work / 20.0
            spend += work
        if tag:
            stats[tag][2] += 1 if asleep else 0
            stats[tag][5] += 1
            stats[tag][4] += sum(1 for b, _ in mems if t - b > MEM_LIFE)
        mems = [(b, mv) for b, mv in mems if t - b <= MEM_LIFE]
        need = spend / EFF
        if supply == "cable":
            continue
        if bat >= need:
            bat -= need
        else:
            bat = 0.0
            off = True
            blackouts += 1
            mems = []
            tired += BLACK_TIRED
            value -= BLACK_COST
            asleep = False
    if trace is not None:
        trace.update(stats=stats, blackouts=blackouts)
    return value


SPACE = {
    "lam": [0.002, 0.005, 0.01, 0.02, 0.04, 0.07, 0.1, 0.15, 0.2, 0.3, 0.5, 0.8, 1.2, 2.0, 4.0],
    "S": [0.5, 1, 2, 4, 6, 8, 12, 16, 20, 25, 30, 40, 55, 70, 90],
    "b": [0.0, 0.2, 0.4, 0.6, 0.8, 0.9, 0.95],
    "mk": [0.05, 0.1, 0.25, 0.5, 1, 2, 4, 8, 16],
    "a": [0.0, 0.2, 0.4, 0.6, 0.8, 0.9, 0.95, 0.99],
    "k": [0.0, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12],
    "r": [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
    "rq": [0.02, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 1e9],
    "m": [1.5, 2, 3, 5, 8, 12, 20, 35, 50, 100, 200, 500],
}
NEEDS = {
    "cable": ["lam", "S", "b", "mk", "rq"],
    "saver": ["lam", "S", "b", "mk", "rq", "a", "r", "m"],
    "hunger": ["lam", "S", "b", "mk", "rq", "a", "k"],
    "forecast": ["lam", "S", "b", "mk", "rq", "a", "k"],
}


def score(args):
    kind, p, seeds, supply = args
    return sum(run(kind, p, s, supply) for s in seeds) / len(seeds)


def tune(pool, kind, supply="sun", n=600, rseed=26, cap=CAP):
    rng = random.Random(rseed)
    cands = [dict({k: rng.choice(SPACE[k]) for k in NEEDS[kind]}, cap=cap) for _ in range(n)]
    vals = pool.map(score, [(kind, c, range(10), supply) for c in cands])
    i = max(range(n), key=lambda j: vals[j])
    return cands[i], vals[i]


def held(pool, kind, p, supply="sun"):
    return pool.map(score, [(kind, p, [s], supply) for s in range(10, 40)])


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    mu = sum(d) / len(d)
    se = math.sqrt(sum((v - mu) ** 2 for v in d) / (len(d) - 1) / len(d))
    return mu, se


def edges(p):
    out = []
    for k, v in p.items():
        if k == "cap":
            continue
        if v in (SPACE[k][0], SPACE[k][-1]) and k not in ("b", "a", "k", "rq"):
            out.append(k)
    return out


def main():
    sun, _ = world(0)
    print("026: felt hunger (600 random joint settings each from widened ranges; tuned on seeds 0-9, scored on 10-39)")
    print(f"sanity: seed 0 sun = {sum(sun) / DAYS:.0f} Wh a day on average; body alone needs {24 * B_AWAKE:.0f} Wh awake all day\n")
    with Pool(4) as pool:
        res = {}
        for kind in ("cable", "saver", "hunger", "forecast"):
            p, tv = tune(pool, kind)
            res[kind] = (p, held(pool, kind, p))
            print(f"tuned {kind:<9} train {tv:7.0f}  edges {edges(p)}  {p}", flush=True)
        ref = res["cable"][1]
        sav = res["saver"][1]
        print("\nWorker                         held-out value   vs cable mind       vs power-saver")
        names = {"cable": "cable mind (ignores battery)", "saver": "power-saver switch",
                 "hunger": "felt hunger", "forecast": "hunger + forecast"}
        for kind in ("cable", "saver", "hunger", "forecast"):
            v = res[kind][1]
            mu, se = paired(v, ref)
            extra = "" if kind == "cable" else f"{mu:+8.0f} (se {se:.0f})"
            if kind in ("hunger", "forecast"):
                m2, s2 = paired(v, sav)
                extra += f"   {m2:+8.0f} (se {s2:.0f})"
            print(f"{names[kind]:<30} {sum(v) / 30:12.0f}   {extra}")
        for sup, label in (("steady", "cable mind, steady supply (same yearly energy)"), ("cable", "cable mind, unlimited cable")):
            p, _ = tune(pool, "cable", sup)
            v = held(pool, "cable", p, sup)
            mu, se = paired(v, ref)
            print(f"{label:<30} {sum(v) / 30:12.0f}   {mu:+8.0f} (se {se:.0f})   {p}", flush=True)
    print("\nBigger reserves (battery size, 300 random joint settings each; held-out value):")
    with Pool(4) as pool:
        for cap in (300, 600, 1200, 2400, 4800):
            row = []
            for kind in ("cable", "forecast"):
                p, _ = tune(pool, kind, n=300, cap=cap)
                row.append(held(pool, kind, p))
            mu, se = paired(row[1], row[0])
            print(f"battery {cap:5d} Wh   cable mind {sum(row[0]) / 30:7.0f}   hunger + forecast {sum(row[1]) / 30:7.0f}   gain {mu:+6.0f} (se {se:.0f})", flush=True)
    print("\nBlackouts a year and behaviour, held-out seeds 10-39 (daytime hours only; hungry: battery under 40% full; fed: over 70%):")
    print(f"{'worker':<10}{'blackouts':>10} | {'hungry: asleep':>15}{'depth':>7}{'kept':>6} | {'fed: asleep':>12}{'depth':>7}{'kept':>6}")
    for kind in ("cable", "saver", "hunger", "forecast"):
        p = res[kind][0]
        tot = {"hungry": [0] * 6, "fed": [0] * 6}
        b = 0
        for s in range(10, 40):
            tr = {}
            run(kind, p, s, trace=tr)
            b += tr["blackouts"]
            for g in tot:
                tot[g] = [x + y for x, y in zip(tot[g], tr["stats"][g])]
        cells = []
        for g in ("hungry", "fed"):
            n, dsum, sl, kept, lost, hours = tot[g]
            cells.append(f"{sl / max(1, hours):15.2f}{dsum / max(1, n):7.2f}{kept / max(1, kept + lost):6.2f}")
        print(f"{kind:<10}{b / 30:10.1f} | {cells[0]} | {cells[1]}")
    return res


if __name__ == "__main__":
    main()
