"""004: Two forms against three copies, at fairer storage, and under burst damage.

Follows 003 (Healing while she sleeps). There, three copies (3x storage) lost
fewer memories than two forms kept as a Hamming(7,4) code (1.75x). Open question:
is that because copies are better, or only because they had more storage?

Here the "two forms" are a stronger code, the extended Golay code (24,12):
each 12 bits of meaning are stored as themselves (form 1) plus 12 check bits
(form 2). Either form plus a little of the other rebuilds the whole. It fixes any
3 wrong bits in each 24-bit block (Golay 1949). 64 bits of meaning take
6 blocks = 144 bits (2.25x), less than three copies (3x).

Damage models (per day):
  random   each stored bit flips with chance P
  burst    background P = 1e-4, plus each memory takes, with chance 0.02,
           a burst of 8 neighbouring bits flipped at once (a scratch, a bad cell row)
Layouts:
  plain        blocks stored one after another
  interleaved  bit k of every block stored side by side, so a burst is spread
               across many blocks
Python 3, standard library only:  python memory_codes.py > results.txt
"""
import math
import random

BITS, MEMS, DAYS, SEEDS = 64, 1000, 365, range(10)

# ---- extended Golay (24,12): G = [I | B]
B_ROWS = ["110111000101", "101110001011", "011100010111", "111000101101",
          "110001011011", "100010110111", "000101101111", "001011011101",
          "010110111001", "101101110001", "011011100011", "111111111110"]
B = [int(r, 2) for r in B_ROWS]


def g_check(data12):
    c = 0
    for i in range(12):
        if (data12 >> (11 - i)) & 1:
            c ^= B[i]
    return c


def popcount(x):
    return bin(x).count("1")


# syndrome -> error pattern of weight <= 3 (24-bit: data<<12 | check)
SYND = {}
for w in range(0, 4):
    def rec(start, left, pattern):
        if left == 0:
            d, c = pattern >> 12, pattern & 0xFFF
            s = c ^ g_check(d)
            if s not in SYND or popcount(SYND[s]) > popcount(pattern):
                SYND[s] = pattern
            return
        for pos in range(start, 24):
            rec(pos + 1, left - 1, pattern | (1 << pos))
    rec(0, w, 0)


def golay_min_distance():
    return min(popcount(d) + popcount(g_check(d)) for d in range(1, 4096))


def golay_decode(word24):
    d, c = word24 >> 12, word24 & 0xFFF
    e = SYND.get(c ^ g_check(d))
    if e is not None:
        word24 ^= e
    return word24 >> 12, word24


# ---- Hamming (7,4), as in 003
def h_encode(n):
    d0, d1, d2, d3 = (n >> 0) & 1, (n >> 1) & 1, (n >> 2) & 1, (n >> 3) & 1
    return [d0 ^ d1 ^ d3, d0 ^ d2 ^ d3, d0, d1 ^ d2 ^ d3, d1, d2, d3]


def h_decode(b):
    b = list(b)
    s = (b[0] ^ b[2] ^ b[4] ^ b[6]) | (b[1] ^ b[2] ^ b[5] ^ b[6]) << 1 | (b[3] ^ b[4] ^ b[5] ^ b[6]) << 2
    if s:
        b[s - 1] ^= 1
    return b[2] | b[4] << 1 | b[5] << 2 | b[6] << 3, b


def bits_of(x, n):
    return [(x >> i) & 1 for i in range(n)]


def int_of(bs):
    return sum(b << i for i, b in enumerate(bs))


class Store:
    """cells: physical bits. order[k] = physical position of logical bit k."""
    def __init__(self, logical, interleave_blocks=None):
        n = len(logical)
        if interleave_blocks:
            nb = interleave_blocks
            size = n // nb
            self.order = [(k % size) * nb + (k // size) for k in range(n)]
        else:
            self.order = list(range(n))
        self.cells = [0] * n
        self.write(logical)

    def read_logical(self):
        return [self.cells[p] for p in self.order]

    def write(self, logical):
        for k, b in enumerate(logical):
            self.cells[self.order[k]] = b


class Three:
    cost = 3.0
    def __init__(self, m, inter): self.s = Store(bits_of(m, BITS) * 3, 3 if inter else None)
    def meaning(self):
        c = self.s.read_logical()
        return int_of([1 if c[i] + c[i + BITS] + c[i + 2 * BITS] >= 2 else 0 for i in range(BITS)])
    def repair(self): self.s.write(bits_of(self.meaning(), BITS) * 3)


class Hamming:
    cost = 1.75
    def __init__(self, m, inter):
        self.s = Store([b for i in range(16) for b in h_encode((m >> 4 * i) & 15)], 16 if inter else None)
    def _blocks(self):
        c = self.s.read_logical()
        return [c[7 * i:7 * i + 7] for i in range(16)]
    def meaning(self): return sum(h_decode(b)[0] << 4 * i for i, b in enumerate(self._blocks()))
    def repair(self): self.s.write([x for b in self._blocks() for x in h_decode(b)[1]])


class Golay:
    cost = 2.25
    def __init__(self, m, inter):
        padded = m << 8                      # 72 bits = 6 blocks of 12
        words = []
        for i in range(6):
            d = (padded >> (12 * i)) & 0xFFF
            words.append((d << 12) | g_check(d))
        self.s = Store([b for w in words for b in bits_of(w, 24)], 6 if inter else None)
    def _words(self):
        c = self.s.read_logical()
        return [int_of(c[24 * i:24 * i + 24]) for i in range(6)]
    def meaning(self):
        padded = sum(golay_decode(w)[0] << (12 * i) for i, w in enumerate(self._words()))
        return padded >> 8
    def repair(self): self.s.write([b for w in self._words() for b in bits_of(golay_decode(w)[1], 24)])


def poisson(rnd, lam):
    limit, k, prod = math.exp(-lam), 0, rnd.random()
    while prod > limit:
        k += 1
        prod *= rnd.random()
    return k


def run(cls, inter, damage, p, sleep_every, seed):
    rnd = random.Random(seed)
    truth = [rnd.getrandbits(BITS) for _ in range(MEMS)]
    mems = [cls(m, inter) for m in truth]
    size = len(mems[0].s.cells)
    touched = set()
    for day in range(1, DAYS + 1):
        for _ in range(poisson(rnd, p * size * MEMS)):
            i = rnd.randrange(MEMS)
            mems[i].s.cells[rnd.randrange(size)] ^= 1
            touched.add(i)
        if damage == "burst":
            for _ in range(poisson(rnd, 0.02 * MEMS)):
                i = rnd.randrange(MEMS)
                start = rnd.randrange(size - 8)
                for k in range(start, start + 8):
                    mems[i].s.cells[k] ^= 1
                touched.add(i)
        if sleep_every and day % sleep_every == 0:
            for i in touched:
                mems[i].repair()
            touched.clear()
    return sum(1 for s, m in zip(mems, truth) if s.meaning() != m) / MEMS


def main():
    print("004: two forms against three copies, fairer storage, burst damage")
    print(f"check: extended Golay minimum distance = {golay_min_distance()} (should be 8);"
          f" correctable syndromes = {len(SYND)} of 4096\n")
    schemes = [("Hamming 7,4 two forms", Hamming), ("Golay 24,12 two forms", Golay), ("three copies", Three)]
    settings = [("random", 1e-3, 1), ("random", 1e-3, 7), ("random", 3e-3, 1),
                ("burst", 1e-4, 1), ("burst", 1e-4, 7)]
    print("Share of 1,000 memories whose meaning changed after a year, mean of 10 worlds\n")
    head = f"{'damage':<8}{'P':>8}{'sleep':>7}  " + "".join(f"{n:>26s}" for n, _ in schemes)
    for inter in (False, True):
        print("layout:", "interleaved" if inter else "plain")
        print(head)
        print(f"{'':<8}{'':>8}{'':>7}  " + "".join(f"{f'{c.cost:.2f}x storage':>26s}" for _, c in schemes))
        for damage, p, every in settings:
            row = f"{damage:<8}{p:>8g}{every:>6}d  "
            for _, cls in schemes:
                ls = [run(cls, inter, damage, p, every, s) for s in SEEDS]
                row += f"{100 * sum(ls) / len(ls):>25.1f}%"
            print(row)
        print()


if __name__ == "__main__":
    main()
