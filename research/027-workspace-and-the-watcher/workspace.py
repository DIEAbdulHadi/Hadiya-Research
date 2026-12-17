"""027: the global workspace and the watcher's gap.

Global Workspace Theory (Baars 1988): many unconscious specialists compete and
the winner is broadcast to the whole mind. Global Neuronal Workspace (Dehaene
and Naccache 2001): conscious access is a sudden "ignition" once the broadcast
content is amplified enough. My manuscript adds "the watcher and the
gap between stimulus and response": the conscious layer can hold a response
back.

World: a being with M specialist modules and one body that can do one thing a
step. Things happen (Poisson, rate r a step). Each has a true value v (normal,
mean 0, sd 1: half are worth doing, half would do harm) and is calm (value
keeps 98% a step) or urgent (keeps 60% a step). The module that notices it
gets one noisy reading of v (noise sd s). Anything waiting more than 40 steps
is lost.

Workers:
  reflex     no workspace: each step, act on the waiting thing whose single
             reading is highest, if that reading is above zero
  everyone   no workspace and no limit: every module reads every waiting
             thing every step, and the body acts on the best (the costly rival)
  workspace  the most salient waiting thing (salience = size of its reading,
             times uw if urgent) is broadcast; while it is in the
             workspace every module adds its own reading (each a little
             noisier, 1.5 s), so evidence builds
    no feeling     ignition with urgency left out of salience (uw = 1)
    fixed gap      hold it g steps, then act if the average reading > 0
    ignition       act once the evidence is z standard errors above 0, drop
                   it once z below (one threshold for everything)
    felt urgency   ignition with two thresholds, one for calm things and one
                   for urgent ones (a feeling sets how long the watcher waits)
Settings tuned on seeds 0-9 (grid), scored on seeds 10-39; paired se.
Python 3, standard library only:  python workspace.py > results.txt
"""
import math
import random

STEPS, LIFE = 4000, 40
KEEP = {"calm": 0.98, "urgent": 0.6}


def world(seed, rate, s, urgent_share=0.3):
    rng = random.Random(seed)
    ev = []
    for t in range(STEPS):
        n, x = 0, math.exp(-rate)
        acc, u = x, rng.random()
        while u > acc:
            n += 1
            x *= rate / n
            acc += x
        for _ in range(n):
            v = rng.gauss(0, 1)
            kind = "urgent" if rng.random() < urgent_share else "calm"
            ev.append((t, v, kind, v + rng.gauss(0, s)))
    return ev


def run(worker, p, seed, rate, s, M=8):
    events = world(seed, rate, s)
    rng = random.Random(seed + 77)
    wait = []  # [born, v, kind, sum_readings, n_readings]
    i = 0
    total = 0.0
    focus = None
    held = 0
    acted = dropped = lost = 0
    reads = 0
    for t in range(STEPS):
        while i < len(events) and events[i][0] == t:
            b, v, k, r0 = events[i]
            wait.append([b, v, k, r0, 1])
            i += 1
        keep = []
        for w in wait:
            if t - w[0] > LIFE and w is not focus:
                lost += 1
            else:
                keep.append(w)
        wait = keep
        if not wait:
            continue
        if worker == "everyone":
            # no bottleneck: every module reads every waiting thing every step
            for w in wait:
                for _ in range(M):
                    w[3] += w[1] + rng.gauss(0, 1.5 * s)
                    w[4] += 1
                    reads += 1
            best = max(wait, key=lambda w: (w[3] / w[4]) * (p.get("uw", 1.0) if w[2] == "urgent" else 1.0))
            if best[3] / best[4] > 0:
                total += best[1] * KEEP[best[2]] ** (t - best[0])
                acted += 1
                wait.remove(best)
            continue
        if worker == "reflex":
            best = max(wait, key=lambda w: w[3] / w[4])
            if best[3] / best[4] > 0:
                total += best[1] * KEEP[best[2]] ** (t - best[0])
                acted += 1
                wait.remove(best)
            continue
        # workspace: pick the most salient thing if nothing is in focus
        if focus is None or focus not in wait:
            focus = max(wait, key=lambda w: abs(w[3] / w[4]) * (p.get("uw", 1.0) if w[2] == "urgent" else 1.0))
            held = 0
        # broadcast: every module adds a reading
        for _ in range(M):
            focus[3] += focus[1] + rng.gauss(0, 1.5 * s)
            focus[4] += 1
            reads += 1
        held += 1
        mean = focus[3] / focus[4]
        decide = None
        if worker == "fixed":
            if held >= p["g"]:
                decide = mean > 0
        else:
            z = p["z"] if worker in ("ignition", "plain") else (p["zu"] if focus[2] == "urgent" else p["zc"])
            se = 1.5 * s / math.sqrt(focus[4])
            if mean > z * se:
                decide = True
            elif mean < -z * se or held >= p.get("cap", 30):
                decide = mean > 0 if held >= p.get("cap", 30) else False
        if decide is not None:
            if decide:
                total += focus[1] * KEEP[focus[2]] ** (t - focus[0])
                acted += 1
            else:
                dropped += 1
            wait.remove(focus)
            focus = None
    if p.get("_reads"):
        return reads / STEPS
    return total


UW = (1, 2, 4, 8, 16, 32, 100, 1000)
ZS = (0, 0.25, 0.5, 1, 1.5, 2, 3, 4)
GRID = {
    "reflex": [{}],
    "everyone": [{"uw": uw} for uw in UW],
    "plain": [{"z": z, "uw": 1} for z in ZS],
    "fixed": [{"g": g, "uw": uw} for g in (1, 2, 3, 5, 8, 13) for uw in UW],
    "ignition": [{"z": z, "uw": uw} for z in ZS for uw in UW],
    "felt": [{"zc": zc, "zu": zu, "uw": uw} for zc in (0, 0.25, 0.5, 1, 2) for zu in (0, 0.25, 0.5, 1, 2) for uw in (4, 16, 32, 100, 1000)],
}


def _score(a):
    worker, p, rate, s = a
    return sum(run(worker, p, sd, rate, s) for sd in range(10)) / 10


def tune(worker, rate, s):
    from multiprocessing import Pool
    with Pool(4) as pool:
        vals = pool.map(_score, [(worker, p, rate, s) for p in GRID[worker]])
    i = max(range(len(vals)), key=lambda j: vals[j])
    return GRID[worker][i]


def main():
    print("027: global workspace and the watcher's gap (grid-tuned on seeds 0-9; scored on 10-39)")
    ev = world(0, 0.5, 1.0)
    print(f"sanity: rate 0.5 over {STEPS} steps gives {len(ev)} things (expected about {0.5 * STEPS:.0f}); "
          f"share worth doing {sum(1 for e in ev if e[1] > 0) / len(ev):.2f} (expected 0.50)\n")
    names = {"reflex": "reflex (no workspace)", "everyone": "everyone reads everything",
             "plain": "workspace, no feeling", "fixed": "workspace, fixed gap", "ignition": "workspace, ignition",
             "felt": "workspace, felt urgency"}
    for rate in (0.3, 0.8):
        for s in (0.5, 1.0, 2.0):
            tuned = {w: tune(w, rate, s) for w in GRID}
            held = {w: [run(w, tuned[w], sd, rate, s) for sd in range(10, 40)] for w in GRID}
            print(f"things per step {rate}, reading noise {s}")
            for w in GRID:
                v = held[w]
                line = f"  {names[w]:<26} {sum(v) / 30:8.1f}"
                if w != "reflex":
                    d = [a - b for a, b in zip(v, held["reflex"])]
                    mu = sum(d) / 30
                    se = math.sqrt(sum((x - mu) ** 2 for x in d) / 29 / 30)
                    line += f"   vs reflex {mu:+7.1f} (se {se:.1f})"
                if w == "felt":
                    d = [a - b for a, b in zip(v, held["ignition"])]
                    mu = sum(d) / 30
                    se = math.sqrt(sum((x - mu) ** 2 for x in d) / 29 / 30)
                    line += f"   vs one threshold {mu:+6.1f} (se {se:.1f})"
                rd = sum(run(w, dict(tuned[w], _reads=1), sd, rate, s) for sd in range(10, 40)) / 30
                print(line + f"   readings/step {rd:5.1f}   {tuned[w]}", flush=True)
            print()


if __name__ == "__main__":
    main()
