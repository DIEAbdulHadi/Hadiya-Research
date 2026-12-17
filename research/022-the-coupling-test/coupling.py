"""022: the coupling test (T-29) in simulation.

Article 021 found that a tool with six bolted-on features can pass the six
tests, and proposed a seventh: change one life process and measure the others.
This test checks two things:
  1. does the seventh test tell a coupled being from a tool with the same
     features kept separate?
  2. does coupling help the being live better, or only look more alive?

A day-by-day toy life (365 days, 100 tasks a day). Both systems have the same
five processes:
  memory   1,000 items; each is damaged with chance 0.002 a day; damaged items
           cause mistakes (+5% error per 100% damaged); sleep repairs
           min(1, sleep_hours / 8) x 60% of damaged items
  sleep    8 hours a night
  worry    a level that rises with each mistake found (0.1) and halves every day;
           tasks are checked with chance 0.1 + worry / (1 + worry)
  caution  a level that rises with each attack caught (0.2) and halves every day;
           an attack is caught with chance 0.5 + 0.4 x caution / (1 + caution)
  attacks  campaigns start on 2% of days and last 3 days; 10 attacks a day;
           a missed attack poisons 2% of memory items
Base error rate 2% a task. Costs: a check 1, a missed mistake 20, a missed attack 50.

Each hour of sleep lost adds 0.5% error the next day (tiredness), in both.
Coupled being (one life): the same, plus four links
  - stress costs sleep: caution above 1 costs sleep (up to 2 hours)
  - damage raises worry: damaged memory found while checking (0.02 per item)
  - caution raises worry: worry += 0.3 x caution each day
  - poison repaired first: poisoned items are repaired at twice the rate in sleep
Each link is also tested alone.
Tool (six features): none of those links.

The coupling test: on day 100, change one process (skip a night's sleep;
damage 10% of memory; an attack burst of 30; halve repair for good) and compare
the next 3 days with the same run without the change (same random numbers).
A process counts as moved if its 3-day mean changes by more than 10% (or 0.02
when its control value is near zero). Coupling score = number of other
processes moved, summed over the four changes (most 16).
Python 3, standard library only:  python coupling.py > results.txt
"""
import math
import random

DAYS, TASKS, ITEMS = 365, 100, 1000


LINKS = ("stress costs sleep", "damage raises worry", "caution raises worry", "poison repaired first")


def life(coupled, seed, change=None, cday=100):
    """coupled: True (all links), False (none), or a set of link names."""
    links = set(LINKS) if coupled is True else (set() if not coupled else set(coupled))
    rnd = random.Random(seed)
    dmg = 0.0          # fraction of memory damaged (ordinary)
    poison = 0.0       # fraction poisoned by attacks
    worry = caution = 0.0
    repair = 0.6
    campaign = 0
    cost = 0.0
    log = []
    for day in range(DAYS):
        # night before the day
        sleep = 8.0
        if "stress costs sleep" in links and caution > 1:
            sleep -= min(2.0, caution - 1)
        if change == "skip sleep" and day == cday:
            sleep = 0.0
        if change == "halve repair" and day == cday:
            repair = 0.3
        frac = min(1.0, sleep / 8) * repair
        poison -= poison * min(1.0, frac * (2 if "poison repaired first" in links else 1))
        dmg -= dmg * frac
        lost_sleep = 8 - sleep
        # the day
        dmg += (1 - dmg - poison) * 0.002 + (rnd.random() - 0.5) * 0.0004
        dmg = max(0.0, dmg)
        if change == "damage memory" and day == cday:
            dmg = min(1.0, dmg + 0.10)
        err = 0.02 + 0.05 * (dmg + poison) + 0.005 * lost_sleep      # tiredness, whenever sleep is lost
        check = 0.1 + worry / (1 + worry)
        found_dmg = 0
        for _ in range(TASKS):
            wrong = rnd.random() < err
            checked = rnd.random() < check
            if checked:
                cost += 1
                if wrong:
                    worry += 0.1
                if rnd.random() < dmg + poison:
                    found_dmg += 1
            elif wrong:
                cost += 20
        if "damage raises worry" in links:
            worry += 0.02 * found_dmg
        if campaign == 0 and rnd.random() < 0.02:
            campaign = 3
        attacks = 10 if campaign else 0
        if change == "attack burst" and day == cday:
            attacks += 30
        if campaign:
            campaign -= 1
        caught = 0
        for _ in range(attacks):
            if rnd.random() < 0.5 + 0.4 * caution / (1 + caution):
                caught += 1
            else:
                cost += 50
                poison = min(1.0, poison + 0.02)
        caution += 0.2 * caught
        if "caution raises worry" in links:
            worry += 0.3 * caution
        log.append({"cost": cost, "sleep": sleep, "memory damaged": dmg + poison, "worry": worry, "checking": check, "caution": caution})
        worry *= 0.5
        caution *= 0.5
    return cost, log


CHANGES = {"skip sleep": "sleep", "damage memory": "memory damaged", "attack burst": "caution", "halve repair": "memory damaged"}
PROCS = ["sleep", "memory damaged", "worry", "checking", "caution"]


def moved(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    if abs(mb) < 0.05:
        return abs(ma - mb) > 0.02
    return abs(ma - mb) / abs(mb) > 0.10


def coupling_score(coupled, seed):
    _, base = life(coupled, seed)
    score, detail = 0, {}
    for ch, own in CHANGES.items():
        _, log = life(coupled, seed, ch)
        hits = []
        for p in PROCS:
            if p == own:
                continue
            a = [log[d][p] for d in range(100, 103)]
            b = [base[d][p] for d in range(100, 103)]
            if moved(a, b):
                hits.append(p)
        score += len(hits)
        detail[ch] = hits
    return score, detail


def main():
    print("022: the coupling test (T-29)\n")
    for name, coupled in (("tool (six separate features)", False), ("coupled being (one life)", True)):
        scores = [coupling_score(coupled, s)[0] for s in range(40)]
        print(f"{name:<30} coupling score: mean {sum(scores) / len(scores):.1f} of 16 (range {min(scores)} to {max(scores)})")
        _, det = coupling_score(coupled, 0)
        for ch, hits in det.items():
            print(f"    {ch:<15} moved: {', '.join(hits) if hits else 'nothing else'}")
    print("\nDoes coupling help her live better? Cost over a year (40 runs; lower is better)")
    costs = {}
    for name, coupled in (("tool", False), ("coupled", True)):
        costs[name] = [life(coupled, s)[0] for s in range(40)]
        print(f"    {name:<8} mean cost {sum(costs[name]) / 40:,.0f}")
    def diff(x, y):
        d = [a - b for a, b in zip(x, y)]
        mu = sum(d) / len(d)
        return mu, math.sqrt(sum((v - mu) ** 2 for v in d) / (len(d) - 1) / len(d))
    mu, se = diff(costs["coupled"], costs["tool"])
    print(f"    coupled minus tool: {mu:+,.0f} (se {se:,.0f})")
    print("\nOne link at a time, added to the tool (cost change against the tool; negative = better):")
    for link in LINKS:
        c = [life({link}, s)[0] for s in range(40)]
        mu, se = diff(c, costs["tool"])
        sc = sum(coupling_score({link}, s)[0] for s in range(40)) / 40
        print(f"    + {link:<24}{mu:>+8,.0f} (se {se:,.0f})   coupling score {sc:.1f}")
    print("\nRecovery: extra cost in the 10 days after each change (change minus no change; 40 runs)")
    print(f"    {'change':<16}{'tool':>10}{'coupled':>10}{'coupled minus tool':>22}")
    for ch in CHANGES:
        rec = {}
        for name, cpl in (("tool", False), ("coupled", True)):
            vals = []
            for sd in range(40):
                _, a = life(cpl, sd, ch)
                _, b = life(cpl, sd)
                vals.append((a[109]["cost"] - a[99]["cost"]) - (b[109]["cost"] - b[99]["cost"]))
            rec[name] = vals
        mu, se = diff(rec["coupled"], rec["tool"])
        print(f"    {ch:<16}{sum(rec['tool']) / 40:>10,.0f}{sum(rec['coupled']) / 40:>10,.0f}{mu:>+14,.0f} (se {se:,.0f})")
    best = {l for l in LINKS if l != "stress costs sleep"}
    c = [life(best, s)[0] for s in range(40)]
    mu, se = diff(c, costs["tool"])
    sc = sum(coupling_score(best, s)[0] for s in range(40)) / 40
    print(f"    all links except stress costs sleep: {mu:+,.0f} (se {se:,.0f})   coupling score {sc:.1f}")


if __name__ == "__main__":
    main()
