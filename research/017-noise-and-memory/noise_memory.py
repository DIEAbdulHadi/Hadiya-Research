"""017: noise against memory. How much physical noise does a small circuit
need to count as integrated under IIT 4.0, and how much memory does that
noise cost?

Research 012 part 2 found that PyPhi's IIT 4.0 gives every perfectly
deterministic circuit we tried phi = 0, while a 3-node XOR loop with 10% noise
gave 0.456 (T-23, "noise is not the enemy"). Research 003 and 004 fight noise
to keep memories. This test measures both on the same circuits.

Circuits (3 binary units, each updated from the present state every step):
  xor loop       each unit = XOR of the other two
  majority       each unit = majority of all three (holds its state: memory)
  copy ring      each unit copies the previous one (a shift register)
  mixed          unit A = majority of all three, B = XOR of A and C, C copies B
Noise: every unit's next value is flipped with chance e.

phi:     IIT 4.0 system phi (PyPhi 2.0, compute='sia'), averaged over the 8 states.
memory:  mutual information (bits) between the state now and the state t steps
         later, starting from a uniformly random state; exact, from the 8x8
         transition matrix. 3 bits is perfect memory of the starting state.
Python 3 with numpy and PyPhi 2.0 (pip install --pre pyphi).
"""
import itertools
import math
import os
import sys

os.environ["PYPHI_WELCOME_OFF"] = "1"
os.environ["PYPHI_AGENT_NOTE_OFF"] = "1"
import numpy as np  # noqa: E402
import pyphi  # noqa: E402

pyphi.config.PROGRESS_BARS = False  # noqa
N = 3
STATES = [tuple((i >> k) & 1 for k in range(N)) for i in range(2 ** N)]   # little-endian, as PyPhi expects


def maj(a, b, c):
    return 1 if a + b + c >= 2 else 0


CIRCUITS = {
    "xor loop": lambda s: (s[1] ^ s[2], s[0] ^ s[2], s[0] ^ s[1]),
    "majority": lambda s: (maj(*s),) * 3,
    "copy ring": lambda s: (s[2], s[0], s[1]),
    "mixed": lambda s: (maj(*s), s[0] ^ s[2], s[1]),
}


def node_tpm(f, e):
    tpm = np.zeros((2 ** N, N))
    for i, s in enumerate(STATES):
        nxt = f(s)
        tpm[i] = [(1 - e) * v + e * (1 - v) for v in nxt]
    return tpm


def state_tpm(f, e):
    """8x8 matrix: probability of moving from state i to state j."""
    P = np.zeros((2 ** N, 2 ** N))
    for i, s in enumerate(STATES):
        p_on = node_tpm(f, e)[i]
        for j, t in enumerate(STATES):
            P[i, j] = np.prod([p_on[k] if t[k] else 1 - p_on[k] for k in range(N)])
    return P


def mutual_info(P, t):
    Pt = np.linalg.matrix_power(P, t)
    joint = Pt / (2 ** N)                     # uniform start
    px = joint.sum(1, keepdims=True)
    py = joint.sum(0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(joint > 0, joint * np.log2(joint / (px * py)), 0.0)
    return float(terms.sum())


def phi(f, e):
    sub = pyphi.Substrate(tpm=node_tpm(f, e))
    vals = []
    for s in STATES:
        try:
            vals.append(pyphi.analyze(sub, s, compute="sia").phi)
        except pyphi.exceptions.StateUnreachableError:
            pass                                # a deterministic circuit cannot reach every state
    return sum(vals) / len(vals), len(vals)


def main():
    names = sys.argv[1:] or list(CIRCUITS)
    print("017: noise against memory (3-unit circuits, PyPhi", pyphi.__version__ + ")")
    print("phi = IIT 4.0 system phi averaged over the states the circuit can reach; memory = bits kept about the starting state\n")
    print(f"{'circuit':<11}{'noise':>7}{'phi':>9}{'states':>8}{'memory t=1':>12}{'t=10':>8}{'t=100':>8}")
    for name in names:
        f = CIRCUITS[name]
        for e in (0.0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.45):
            ph, n = phi(f, e)
            P = state_tpm(f, e)
            m = [mutual_info(P, t) for t in (1, 10, 100)]
            print(f"{name:<11}{e:>7.2f}{ph:>9.4f}{n:>8}{m[0]:>12.3f}{m[1]:>8.3f}{m[2]:>8.3f}", flush=True)
        print()


if __name__ == "__main__":
    main()
