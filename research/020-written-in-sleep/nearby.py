"""020b: interference that hits nearby places. How far apart must the two forms be?

Research 020 assumed that writing while awake damages one form of one memory.
In a real store, a disturbance often damages a run of neighbouring places.
If both forms of a memory sit close together, one disturbance can destroy
both, and nightly repair cannot help.

Store: memory k keeps form 1 at address 2k and form 2 at address 2(k+s)+1,
so its two forms are 2s+1 addresses apart (s = separation, in memories);
addresses wrap around the end of the store (size 2 x 4,800).
Awake write: with chance q = 0.05, it damages a run of w neighbouring
addresses starting at a random place (w = 1, 10 or 50).
Sleep every 24 h (8 h asleep): every memory with one good form is repaired;
a memory with both forms damaged is lost for good.
Compared with 020's "write in sleep" (no awake damage, but waiting
experiences are lost at 1% an hour). 30 days, 10 experiences an hour awake,
20 runs. Score: share of experiences intact at the end.
Python 3, standard library only:  python nearby.py > results_nearby.txt
"""
import random

DAYS, PER_HOUR, AWAKE = 30, 10, 16
K = DAYS * AWAKE * PER_HOUR          # 4,800 memories in the end
A = 2 * K


def run(s, w, q, seed):
    rnd = random.Random(seed)
    written, damaged, lost = 0, set(), set()

    def owner(addr):                  # which memory a form at this address belongs to
        return addr // 2 if addr % 2 == 0 else ((addr - 1) // 2 - s) % K

    def other(addr):
        k = owner(addr)
        return (2 * ((k + s) % K) + 1) if addr % 2 == 0 else 2 * k

    for day in range(DAYS):
        for _ in range(AWAKE * PER_HOUR):
            if rnd.random() < q and written:
                x = rnd.randrange(A)
                for a in range(x, x + w):
                    a %= A
                    if owner(a) < written:
                        damaged.add(a)
            written += 1
        for a in list(damaged):       # sleep: repair from the other form, or lose the memory
            k = owner(a)
            if other(a) in damaged:
                lost.add(k)
        damaged.clear()
    return 1 - len(lost) / written


def main():
    print("020b: interference that hits nearby places (q = 0.05 per awake write; 30 days; 20 runs)")
    print("separation = how many memories apart the two forms of one memory are kept\n")
    print(f"{'burst width':>12}" + "".join(f"{'sep ' + str(s):>11}" for s in (0, 1, 5, 25, 100, 1000)))
    for w in (1, 10, 50):
        row = f"{w:>12}"
        for s in (0, 1, 5, 25, 100, 1000):
            v = sum(run(s, w, 0.05, sd) for sd in range(20)) / 20
            row += f"{100 * v:>10.2f}%"
        print(row, flush=True)
    print("\nfor comparison (020): write in sleep, fast store loses 1% an hour, sleep every 24 h: 92.77% (one form) to 92.82% (two forms)")


if __name__ == "__main__":
    main()
