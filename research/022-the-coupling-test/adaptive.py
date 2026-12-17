"""022b: searching for links that pass both parts of the seventh test.

Research 022 found that the links we first chose (stress costs sleep, caution
raises worry, ...) raised the coupling score without helping her live or
recover better. Here we try links built to serve recovery, each with a price:

  caution adds sleep     caution adds up to 2 hours of sleep (more repair); each
                         extra hour leaves 1/16 of the day's tasks undone (1 each)
  damage targets checks  once she has found damaged memory, tasks that use
                         memory are checked more (not all tasks): their check
                         chance rises by 10 x the share of damage found the day
                         before
  worry deepens repair   worry above 0.15 (reached on about 1 day in 10) makes the
                         night's repair deeper (60% up to 90% of damaged items),
                         at a cost of 20 per deep night. (A first version used
                         0.5, which worry never reached, so the link never acted.)

World as in 022, with one change for everyone: sleep repairs a share
1 - (1 - repair)^(hours / 8) of damaged items, so more sleep repairs more.
Tasks that use damaged memory go wrong 7% of the time, others 2%.
Both parts of the seventh test, for each link alone and for all three:
  coupling  other processes moved after four changes (of 16), against the
            no-link baseline
  recovery  extra cost in the 10 days after damage (10% of memory) and after an
            attack burst (30 attacks), against the no-link baseline
  living    cost over a year
Python 3, standard library only:  python adaptive.py > results_adaptive.txt
"""
import math
import random

DAYS, TASKS = 365, 100
LINKS = ("caution adds sleep", "damage targets checks", "worry deepens repair", "poison repaired first", "damage raises worry")
# world settings: forgiving (as in 022) and harsh (harms one night cannot heal)
WORLD = {"repair": 0.6, "damage": 0.10, "burst": 30, "poison": 0.02, "campaign": 3}
HARSH = {"repair": 0.2, "damage": 0.30, "burst": 60, "poison": 0.05, "campaign": 6}


def life(links, seed, change=None, cday=100):
    rnd = random.Random(seed)
    dmg = poison = worry = caution = 0.0
    repair_base = WORLD["repair"]
    campaign, cost, found_rate = 0, 0.0, 0.0
    log = []
    for day in range(DAYS):
        sleep = 8.0 + (min(2.0, caution) if "caution adds sleep" in links else 0.0)
        if change == "skip sleep" and day == cday:
            sleep = 0.0
        if change == "halve repair" and day == cday:
            repair_base = WORLD["repair"] / 2
        repair = repair_base
        if "worry deepens repair" in links and worry > 0.15:
            repair = repair_base + 0.3 * worry / (1 + worry)
            cost += 20
        frac = 1 - (1 - repair) ** (sleep / 8)
        dmg -= dmg * frac
        poison -= poison * min(1.0, frac * (2 if "poison repaired first" in links else 1))
        lost = max(0.0, 8 - sleep)
        extra = max(0.0, sleep - 8)
        tasks = int(round(TASKS * (1 - extra / 16)))
        cost += TASKS - tasks
        dmg = max(0.0, dmg + (1 - dmg - poison) * 0.002 + (rnd.random() - 0.5) * 0.0004)
        if change == "damage memory" and day == cday:
            dmg = min(1.0, dmg + WORLD["damage"])
        D = dmg + poison
        check = 0.1 + worry / (1 + worry)
        found = 0
        for _ in range(tasks):
            uses_damaged = rnd.random() < D
            err = (0.07 if uses_damaged else 0.02) + 0.005 * lost
            c = check
            if "damage targets checks" in links and rnd.random() < 0.5:     # half of tasks use memory
                c = min(1.0, check + 10 * found_rate)
            wrong = rnd.random() < err
            if rnd.random() < c:
                cost += 1
                if wrong:
                    worry += 0.1
                if uses_damaged:
                    found += 1
            elif wrong:
                cost += 20
        found_rate = found / max(1, tasks)
        if "damage raises worry" in links:
            worry += 0.02 * found
        if campaign == 0 and rnd.random() < 0.02:
            campaign = WORLD["campaign"]
        attacks = (10 if campaign else 0) + (WORLD["burst"] if change == "attack burst" and day == cday else 0)
        if campaign:
            campaign -= 1
        caught = 0
        for _ in range(attacks):
            if rnd.random() < 0.5 + 0.4 * caution / (1 + caution):
                caught += 1
            else:
                cost += 50
                poison = min(1.0, poison + WORLD["poison"])
        caution += 0.2 * caught
        log.append({"cost": cost, "sleep": sleep, "memory damaged": dmg + poison, "worry": worry, "checking": check, "caution": caution})
        worry *= 0.5
        caution *= 0.5
    return cost, log


CHANGES = {"skip sleep": "sleep", "damage memory": "memory damaged", "attack burst": "caution", "halve repair": "memory damaged"}
PROCS = ["sleep", "memory damaged", "worry", "checking", "caution"]


def moved(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    return abs(ma - mb) > 0.02 if abs(mb) < 0.05 else abs(ma - mb) / abs(mb) > 0.10


def coupling(links, seed):
    _, base = life(links, seed)
    n = 0
    for ch, own in CHANGES.items():
        _, log = life(links, seed, ch)
        n += sum(1 for p in PROCS if p != own and moved([log[d][p] for d in range(100, 103)], [base[d][p] for d in range(100, 103)]))
    return n


def recovery(links, seed, ch):
    _, a = life(links, seed, ch)
    _, b = life(links, seed)
    return (a[109]["cost"] - a[99]["cost"]) - (b[109]["cost"] - b[99]["cost"])


def diff(x, y):
    d = [a - b for a, b in zip(x, y)]
    mu = sum(d) / len(d)
    return mu, math.sqrt(sum((v - mu) ** 2 for v in d) / (len(d) - 1) / len(d))


def table():
    seeds = range(40)
    base_cost = [life(set(), s)[0] for s in seeds]
    base_cpl = [coupling(set(), s) for s in seeds]
    base_rec = {ch: [recovery(set(), s, ch) for s in seeds] for ch in ("damage memory", "attack burst")}
    print(f"no links: yearly cost {sum(base_cost) / 40:,.0f}; coupling {sum(base_cpl) / 40:.1f} of 16; "
          f"recovery cost after damage {sum(base_rec['damage memory']) / 40:,.0f}, after attack burst {sum(base_rec['attack burst']) / 40:,.0f}\n")
    print(f"{'links':<44}{'coupling':>10}{'living (yearly cost)':>24}{'recovery after damage':>26}{'after attack burst':>24}")
    sets = [{l} for l in LINKS] + [set(LINKS[:3]), set(LINKS)]
    for ls in sets:
        name = next(iter(ls)) if len(ls) == 1 else ("the three recovery links" if len(ls) == 3 else "all five")
        cpl = sum(coupling(ls, s) for s in seeds) / 40
        mu_c, se_c = diff([life(ls, s)[0] for s in seeds], base_cost)
        r = []
        for ch in ("damage memory", "attack burst"):
            mu, se = diff([recovery(ls, s, ch) for s in seeds], base_rec[ch])
            r.append(f"{mu:+,.0f} (se {se:,.0f})")
        print(f"{name:<44}{cpl:>10.1f}{mu_c:>+15,.0f} (se {se_c:,.0f}){r[0]:>26}{r[1]:>24}")


def main():
    global WORLD
    print("022b/022c: links built for recovery (40 runs each; differences are against no links, with standard errors)")
    print("links 4 and 5 (poison repaired first, damage raises worry) are from 022\n")
    print("Forgiving world (022b): repair 60% a night, damage 10%, burst of 30, 2% poison per missed attack, 3-day campaigns")
    table()
    WORLD = dict(HARSH)
    print("\nHarsh world (022c): repair 20% a night, damage 30%, burst of 60, 5% poison per missed attack, 6-day campaigns")
    table()


if __name__ == "__main__":
    main()
