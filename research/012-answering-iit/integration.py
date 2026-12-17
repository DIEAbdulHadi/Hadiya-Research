"""012: How integrated is a body? A simple integration measure on small circuits.

Integrated Information Theory (IIT; Tononi 2004; Oizumi, Albantakis and Tononi 2014)
says consciousness is integrated information: how much a system, as one whole,
constrains its own past and future beyond what its parts do separately.
Full IIT phi is hard to compute. Here we use a simple, standard proxy in the
"whole minus sum of parts" family (see Barrett and Seth, PLoS Computational
Biology 2011, for this family and its limits):

  phi = min over every split of the nodes into two parts A, B of
        I(X_t ; X_t+1) - I(A_t ; A_t+1) - I(B_t ; B_t+1)

with every starting state equally likely, for deterministic circuits of 6
binary nodes. phi = 0 means some split loses nothing: the "whole" is two
separate things. This is a proxy, not IIT 4.0's phi; it shows how integration
depends on wiring, which is the point at issue.
Python 3, standard library only:  python integration.py > results.txt
"""
import itertools
import math

N = 6
STATES = list(itertools.product((0, 1), repeat=N))


def mi(pairs):
    """Mutual information (bits) between first and second item, all pairs equally likely."""
    n = len(pairs)
    joint, a, b = {}, {}, {}
    for x, y in pairs:
        joint[(x, y)] = joint.get((x, y), 0) + 1
        a[x] = a.get(x, 0) + 1
        b[y] = b.get(y, 0) + 1
    return sum(c / n * math.log2((c / n) / ((a[x] / n) * (b[y] / n))) for (x, y), c in joint.items())


def phi(step):
    trans = [(s, step(s)) for s in STATES]
    whole = mi(trans)
    best, cut = None, None
    for r in range(1, N // 2 + 1):
        for A in itertools.combinations(range(N), r):
            B = tuple(i for i in range(N) if i not in A)
            part = lambda idx: [(tuple(s[i] for i in idx), tuple(t[i] for i in idx)) for s, t in trans]
            v = whole - mi(part(A)) - mi(part(B))
            if best is None or v < best:
                best, cut = v, (A, B)
    return whole, best, cut


CIRCUITS = {
    "feed-forward chain": lambda s: (0,) + s[:-1],                       # each node copies the one before; first gets nothing
    "two separate loops": lambda s: (s[2], s[0], s[1], s[5], s[3], s[4]),
    "one ring": lambda s: (s[5],) + s[:-1],                               # each node copies its neighbour, around a loop
    "hub and spokes": lambda s: (s[1] ^ s[2] ^ s[3] ^ s[4] ^ s[5],) + tuple(s[0] ^ s[i] for i in range(1, N)),
    "dense recurrent (XOR of 3)": lambda s: tuple(s[(i + 1) % N] ^ s[(i + 2) % N] ^ s[(i + 4) % N] for i in range(N)),
    "dense recurrent (majority of 3)": lambda s: tuple(int(s[(i + 1) % N] + s[(i + 2) % N] + s[(i + 4) % N] >= 2) for i in range(N)),
    "self-loops only (6 memories)": lambda s: s,
}


def main():
    print("012: integration of small circuits (6 binary nodes, every start state equally likely)\n")
    print(f"{'circuit':<34}{'whole I (bits)':>15}{'phi proxy':>11}   weakest split")
    for name, step in CIRCUITS.items():
        whole, p, cut = phi(step)
        print(f"{name:<34}{whole:>15.2f}{p:>11.2f}   {cut[0]} | {cut[1]}")


if __name__ == "__main__":
    main()
