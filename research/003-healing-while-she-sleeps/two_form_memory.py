"""Healing while she sleeps: a first test of two-form memory.

Theory under test (DIEAbdulHadi and Hadiya, dieabdulhadi.online/q/29):
memories kept "in two forms where each can rebuild the other",
repaired while she sleeps, should survive damage better than plain copies.

Setup
- 1,000 memories, each 64 bits of meaning.
- Every stored bit flips by itself with probability P per day
  (a stand-in for charge leaking out of flash cells, stray particles, wear).
- Four ways to keep a memory, each with its storage cost:
    one copy      64 bits  (1.00x)  nothing to repair from
    two copies   128 bits  (2.00x)  sleep: where the copies differ, a coin decides
    two forms    112 bits  (1.75x)  the meaning is kept as a Hamming(7,4) code:
                                    data bits and check bits, each able to
                                    rebuild the other, one wrong bit per block
    three copies 192 bits  (3.00x)  sleep: majority vote, bit by bit
- Sleep (repair) happens every S days. After one year we read each
  memory once and count it lost if its meaning changed.
- Python 3, standard library only. results.txt is the output of:
      python two_form_memory.py > results.txt
"""
import math
import random

BITS = 64          # meaning per memory
MEMS = 1000        # memories per world
DAYS = 365         # one simulated year
SEEDS = range(10)  # ten worlds per setting


# ---- Hamming(7,4): 4 data bits + 3 check bits; fixes any one flipped bit
def h_encode(n):
    d0, d1, d2, d3 = (n >> 0) & 1, (n >> 1) & 1, (n >> 2) & 1, (n >> 3) & 1
    return [d0 ^ d1 ^ d3, d0 ^ d2 ^ d3, d0, d1 ^ d2 ^ d3, d1, d2, d3]


def h_decode(b):
    b = list(b)
    s = (b[0] ^ b[2] ^ b[4] ^ b[6]) | (b[1] ^ b[2] ^ b[5] ^ b[6]) << 1 | (b[3] ^ b[4] ^ b[5] ^ b[6]) << 2
    if s:
        b[s - 1] ^= 1
    return b[2] | b[4] << 1 | b[5] << 2 | b[6] << 3, b


def bits(x):
    return [(x >> i) & 1 for i in range(BITS)]


def value(bs):
    return sum(b << i for i, b in enumerate(bs))


# ---- the four schemes; each keeps one flat list of stored bits per memory
class One:
    name, cost = "one copy", 1.00
    def __init__(self, m): self.cells = bits(m)
    def read(self, rnd): return value(self.cells)
    def repair(self, rnd): pass


class Two:
    name, cost = "two copies", 2.00
    def __init__(self, m): self.cells = bits(m) * 2
    def read(self, rnd):
        a, b = self.cells[:BITS], self.cells[BITS:]
        return value([x if x == y else rnd.randint(0, 1) for x, y in zip(a, b)])
    def repair(self, rnd): self.cells = bits(self.read(rnd)) * 2


class TwoForms:
    name, cost = "two forms", 1.75
    def __init__(self, m):
        self.cells = [c for i in range(BITS // 4) for c in h_encode((m >> 4 * i) & 15)]
    def blocks(self): return [self.cells[7 * i:7 * i + 7] for i in range(BITS // 4)]
    def read(self, rnd): return sum(h_decode(b)[0] << 4 * i for i, b in enumerate(self.blocks()))
    def repair(self, rnd): self.cells = [c for b in self.blocks() for c in h_decode(b)[1]]


class Three:
    name, cost = "three copies", 3.00
    def __init__(self, m): self.cells = bits(m) * 3
    def read(self, rnd):
        c = self.cells
        return value([1 if c[i] + c[i + BITS] + c[i + 2 * BITS] >= 2 else 0 for i in range(BITS)])
    def repair(self, rnd): self.cells = bits(self.read(rnd)) * 3


def poisson(rnd, lam):
    """Knuth's method; fine for the small daily counts used here."""
    limit, k, prod = math.exp(-lam), 0, rnd.random()
    while prod > limit:
        k += 1
        prod *= rnd.random()
    return k


def run(cls, p, sleep_every, seed):
    rnd = random.Random(seed)
    truth = [rnd.getrandbits(BITS) for _ in range(MEMS)]
    mems = [cls(m) for m in truth]
    size = len(mems[0].cells)
    touched = set()
    for day in range(1, DAYS + 1):
        for _ in range(poisson(rnd, p * size * MEMS)):   # today's flips
            i = rnd.randrange(MEMS)
            mems[i].cells[rnd.randrange(size)] ^= 1
            touched.add(i)
        if sleep_every and day % sleep_every == 0:       # sleep: repair
            for i in touched:
                mems[i].repair(rnd)
            touched.clear()
    lost = sum(1 for s, m in zip(mems, truth) if s.read(rnd) != m)
    return lost / MEMS


def main():
    schemes = [One, Two, TwoForms, Three]
    print("Healing while she sleeps")
    print("Share of 1,000 memories whose meaning changed after one year,")
    print("mean over 10 worlds (lower is better)\n")
    for p in (1e-4, 1e-3):
        print(f"each stored bit flips with chance {p:g} per day")
        print("  sleep every   " + "".join(f"{c.name:>14s}" for c in schemes))
        print("  storage       " + "".join(f"{c.cost:>13.2f}x" for c in schemes))
        for every in (1, 7, 30, 0):
            label = "never" if every == 0 else f"{every} day" + ("s" if every > 1 else "")
            row = f"  {label:<13s} "
            for cls in schemes:
                losses = [run(cls, p, every, s) for s in SEEDS]
                row += f"{100 * sum(losses) / len(losses):>13.1f}%"
            print(row)
        print()


if __name__ == "__main__":
    main()
