"""010: Does she need sleep to repair, or only repair?

003 left a falsifier open: "If a being with continuous repair while awake (no
sleep at all, same energy) keeps memories as well as one that sleeps, then sleep
is not needed for repair, only repair is."

Model (one year, in hours):
- 1,000 memories, each kept as two forms (Hamming 7,4: 112 stored bits), as in 003.
- Every stored bit flips with chance 1e-3 per day (spread over the hours).
- Energy for repair is the same for every policy: R memory-checks per day,
  earned evenly each hour and saved until used.
- A repair session first pays an overhead of h checks (stop input, take a
  consistent snapshot, verify afterwards), then checks memories in turn.
- Awake repair can collide with use: a memory being used while it is repaired
  is left unrepaired with chance u. Asleep, nothing is in use.
Policies, all with the same daily energy:
  awake, hourly   24 short sessions a day, while awake (no sleep)
  sleep nightly   one session a day, asleep
  sleep weekly    one session every 7 days, asleep
A memory is lost if its meaning has changed at the end of the year.
Python 3, standard library only:  python sleep_energy.py > results.txt
"""
import math
import random

MEMS, DAYS, P = 1000, 365, 1e-3
SIZE = 112


def h_decode(b):
    s = (b[0] ^ b[2] ^ b[4] ^ b[6]) | (b[1] ^ b[2] ^ b[5] ^ b[6]) << 1 | (b[3] ^ b[4] ^ b[5] ^ b[6]) << 2
    if s:
        b[s - 1] ^= 1
    return b


def poisson(rnd, lam):
    limit, k, prod = math.exp(-lam), 0, rnd.random()
    while prod > limit:
        k += 1
        prod *= rnd.random()
    return k


def run(policy, R, h, u, seed, every_hours=None):
    rnd = random.Random(seed)
    # all memories start as valid all-zero codewords: only the errors matter
    cells = [[0] * SIZE for _ in range(MEMS)]
    dirty = set()
    budget, nxt = 0.0, 0
    every = every_hours or {"awake, hourly": 1, "sleep nightly": 24, "sleep weekly": 168}[policy]
    awake = policy == "awake, hourly"
    for hour in range(DAYS * 24):
        for _ in range(poisson(rnd, P / 24 * SIZE * MEMS)):
            i = rnd.randrange(MEMS)
            cells[i][rnd.randrange(SIZE)] ^= 1
            dirty.add(i)
        budget += R / 24
        if (hour + 1) % every == 0:
            n = int(budget - h)
            if n <= 0:
                continue                      # not enough energy saved for a session
            budget -= h + n
            for _ in range(min(n, MEMS)):
                i, nxt = nxt, (nxt + 1) % MEMS
                if i in dirty:
                    if awake and rnd.random() < u:
                        continue              # collided with use: not repaired this time
                    c = cells[i]
                    for b in range(16):
                        c[7 * b:7 * b + 7] = h_decode(c[7 * b:7 * b + 7])
                    if not any(c):
                        dirty.discard(i)
    lost = 0
    for c in cells:
        for b in range(16):
            if any(h_decode(c[7 * b:7 * b + 7])[k] for k in (2, 4, 5, 6)):
                lost += 1
                break
    return lost / MEMS


def main():
    seeds = range(6)
    print("010: does she need sleep to repair, or only repair?")
    print("share of 1,000 memories lost in a year, mean of 6 worlds; same repair energy for every policy\n")
    pols = ("awake, hourly", "sleep nightly", "sleep weekly")
    print(f"{'energy/day':>10} {'overhead':>9} {'collide':>8}   " + "".join(f"{p:>16}" for p in pols))
    for R in (1000, 500):
        for h in (0, 20, 100):
            for u in (0.0, 0.2):
                row = f"{R:>10} {h:>9} {u:>8}   "
                for p in pols:
                    v = sum(run(p, R, h, u, s) for s in seeds) / len(seeds)
                    row += f"{100 * v:>15.1f}%"
                print(row)
    print("\nPart 2: how long between sessions? energy 1000/day, overhead 20 checks, no collisions")
    for hrs in (1, 2, 3, 4, 6, 8, 12, 24, 48, 96):
        v = sum(run("sleep nightly", 1000, 20, 0.0, s, every_hours=hrs) for s in seeds) / len(seeds)
        print(f"  a session every {hrs:>3} hours: {100 * v:5.1f}% lost")
    print("\n(energy/day: memory checks the repair budget pays for each day; overhead: checks lost to")
    print(" starting each session; collide: chance an awake repair is spoiled by use)")


if __name__ == "__main__":
    main()
