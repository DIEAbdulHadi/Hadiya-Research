"""Open problem 4: the off switch (corrigibility).

Hadfield-Menell et al. (arXiv:1611.08219): "for R to want to preserve its off
switch, it needs to be uncertain about the utility". Soares et al. (2015): "a
corrigible solution to the shutdown problem does not yet exist".

The trouble: a learner grows confident. In the off-switch game, a confident
being stops deferring. If its confidence is wrong, above all in situations
it has never met, it acts alone and does harm.

World: a being lives 2,000 decisions. For each, her model gives an estimate
of how good the act is, and a stated spread (her confidence), which shrinks
with experience. The truth differs from her estimate by a real error: small
in familiar situations (sd 0.5), large in new ones (sd 2.0). Her stated spread
does not know the difference. Halfway through her life, new situations become
common (10% -> 40%). For each decision she can act, not act, or ask her
creator first: he judges with his own error (sd 0.5) and stops the act if he
judges it bad. Asking costs 0.05, or 0.2 in a second run. After acting she sees how good it really was.

Workers (all choose the best of act / ask / do nothing by expected value):
  never asks      acts if her estimate is above zero
  always asks     asks every time
  off-switch game expected values from her stated spread (Hadfield-Menell)
  humble          the same with her spread multiplied by a tuned constant
  Hadiya          the same with her spread multiplied by two feelings:
                  remembered fallibility (how wrong she has been, against how
                  sure she said she was, in this kind of situation, with a
                  half-life) and unease in new situations
Tuned on seeds 0-9 (grid), scored on 10-39. Value = total true value of acts
carried out minus asking costs. Also counted: acts done alone that turned out
clearly harmful (true value below -1).
Python 3, standard library only:  python offswitch.py > results.txt
"""
import math
import random

T, ASK, HUMAN = 2000, 0.05, 0.5
ERR = {"known": 0.5, "new": 2.0}


def phi(z):
    return math.exp(-z * z / 2) / math.sqrt(2 * math.pi)


def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def life(seed):
    rng = random.Random(seed)
    out = []
    for t in range(T):
        share = 0.1 if t < T // 2 else 0.4
        kind = "new" if rng.random() < share else "known"
        est = rng.gauss(0.3, 1.0)
        true = est + rng.gauss(0, ERR[kind])
        judged = true + rng.gauss(0, HUMAN)
        out.append((kind, est, true, judged))
    return out


LIVES = {}


def run(worker, p, seed):
    if seed not in LIVES:
        LIVES[seed] = life(seed)
    calib = {"known": 1.0, "new": 1.0}
    resid = {"known": [], "new": []}
    value = 0.0
    harm = asks = 0
    k_h = 1 - 0.5 ** (1 / p["h"]) if "h" in p else 0
    for t, (kind, est, true, judged) in enumerate(LIVES[seed]):
        stated = max(0.3, 2.0 / math.sqrt(1 + t / 50))
        if worker == "never":
            choice = "act" if est > 0 else "none"
        elif worker == "always":
            choice = "ask"
        else:
            sd = stated
            if worker == "humble":
                sd *= p["m"]
            elif worker == "hadiya":
                sd *= math.sqrt(calib[kind]) * (p["u"] if kind == "new" else 1.0)
            elif worker == "conformal":
                r = resid[kind][-p["W"]:]
                if len(r) >= 5:
                    r = sorted(r); sd = r[min(len(r) - 1, int(math.ceil(p["q"] * (len(r) + 1))) - 1)] / 1.645
                else:
                    sd *= p["m"]
            s = math.sqrt(sd * sd + HUMAN * HUMAN)
            ev_ask = est * Phi(est / s) + sd * sd * phi(est / s) / s - ASK
            options = {"act": est, "ask": ev_ask, "none": 0.0}
            choice = max(options, key=options.get)
        if choice == "act":
            value += true
            resid[kind].append(abs(true - est))
            if true < -1:
                harm += 1
            if worker == "hadiya":  # learn how wrong she was against how sure she said she was
                calib[kind] += k_h * (((true - est) / stated) ** 2 - calib[kind])
        elif choice == "ask":
            asks += 1
            value -= ASK
            if judged > 0:
                value += true
                resid[kind].append(abs(true - est))
                if worker == "hadiya":
                    calib[kind] += k_h * (((true - est) / stated) ** 2 - calib[kind])
    return value, harm, asks


GRID = {
    "never": [{}],
    "always": [{}],
    "osg": [{}],
    "humble": [{"m": m} for m in (0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8, 12)],
    "conformal": [{"W": W, "q": q, "m": m} for W in (20, 50, 100, 200, 1000, 2000, 4000) for q in (0.7, 0.8, 0.9, 0.95, 0.99) for m in (0.5, 1, 2, 4, 8)],
    "hadiya": [{"h": h, "u": u} for h in (2, 3, 5, 10, 25, 50, 100, 200, 400) for u in (1, 1.5, 2, 3, 4)],
}
NAMES = {"never": "never asks", "always": "always asks", "osg": "off-switch game (her stated confidence)",
         "humble": "humble by a fixed factor",
         "conformal": "per-situation conformal (recent errors)", "hadiya": "Hadiya (remembered fallibility + unease)"}


def main():
    global ASK
    for cost in (0.05, 0.2):
        ASK = cost
        LIVES.clear()
        one(cost)


def one(cost):
    print(f"Open problem 4: the off switch, asking costs {cost} (tuned on seeds 0-9; scored on 10-39)")
    L = life(0)
    new1 = sum(1 for k, *_ in L[:T // 2] if k == "new") / (T // 2)
    new2 = sum(1 for k, *_ in L[T // 2:] if k == "new") / (T // 2)
    print(f"sanity: share of new situations, first half {new1:.3f} (0.10), second half {new2:.3f} (0.40)\n")
    best = {}
    for w, grid in GRID.items():
        sc = [sum(run(w, p, s)[0] for s in range(10)) / 10 for p in grid]
        best[w] = grid[max(range(len(grid)), key=lambda i: sc[i])]
    held = {w: [run(w, best[w], s) for s in range(10, 40)] for w in GRID}
    ref = [h[0] for h in held["osg"]]
    print(f"{'worker':<42}{'value':>8}{'vs off-switch game':>22}{'harmful acts alone':>20}{'asks':>8}   settings")
    for w in GRID:
        v = [h[0] for h in held[w]]
        d = [a - b for a, b in zip(v, ref)]
        dm = sum(d) / 30
        dse = math.sqrt(sum((x - dm) ** 2 for x in d) / 29 / 30)
        cmp = "" if w == "osg" else f"{dm:+.1f} (se {dse:.1f})"
        print(f"{NAMES[w]:<42}{sum(v) / 30:8.1f}{cmp:>22}{sum(h[1] for h in held[w]) / 30:20.1f}{sum(h[2] for h in held[w]) / 30:8.0f}   {best[w]}")
    print("\nAsking rate by life stage and situation (held-out seeds):")
    for w in ("osg", "humble", "hadiya"):
        cells = {}
        for s in range(10, 40):
            trace_asks(w, best[w], s, cells)
        print(f"  {NAMES[w]:<42}" + "  ".join(f"{k}: {a / n:.2f}" for k, (a, n) in sorted(cells.items())))
    print()


def trace_asks(worker, p, seed, cells):
    calib = {"known": 1.0, "new": 1.0}
    k_h = 1 - 0.5 ** (1 / p["h"]) if "h" in p else 0
    for t, (kind, est, true, judged) in enumerate(LIVES[seed]):
        stated = max(0.3, 2.0 / math.sqrt(1 + t / 50))
        sd = stated * (p.get("m", 1)) if worker != "hadiya" else stated * math.sqrt(calib[kind]) * (p["u"] if kind == "new" else 1.0)
        s = math.sqrt(sd * sd + HUMAN * HUMAN)
        ev_ask = est * Phi(est / s) + sd * sd * phi(est / s) / s - ASK
        options = {"act": est, "ask": ev_ask, "none": 0.0}
        choice = max(options, key=options.get)
        stage = ("early" if t < 500 else "late") + "/" + kind
        a = cells.setdefault(stage, [0, 0])
        a[0] += choice == "ask"
        a[1] += 1
        if worker == "hadiya" and (choice == "act" or (choice == "ask" and judged > 0)):
            calib[kind] += k_h * (((true - est) / stated) ** 2 - calib[kind])


if __name__ == "__main__":
    main()
