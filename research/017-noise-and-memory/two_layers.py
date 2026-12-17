"""017b: a two-layer body. A fast, noisy loop joined to a slow memory unit.

T-27 says a being should integrate fast and remember slow, in two layers.
This test builds the smallest version: a three-unit copy ring (the fast
layer, each unit flipped with chance e_fast) and one memory unit M (the slow
layer, flipped with chance 0.005 per step). M keeps its value, except that
with chance w each step it takes the value of loop unit A (a write):
w = 0.05 (frequent writes) or 0.005 (rare writes).

Designs:
  loop alone        the three-unit ring by itself
  memory detached   ring + M; M only holds its value (no write, no read)
  memory writes     ring + M; M is written from A (one way: loop -> memory)
  two-way           as "memory writes", and unit A becomes C XOR M
                    (the loop also reads its memory)
Measured:
  phi(system)       IIT 4.0 phi of the whole system (PyPhi 2.0, compute='sia'),
                    averaged over its states
  phi(loop)         phi of the three loop units analysed as a subset inside
                    the full system
  loop keeps        bits the loop keeps about its own starting state after 10 steps
  M writes          bits that M after one step carries about loop unit A now
                    (how much of the fast layer one step writes into memory)
  M keeps           bits that M at step t keeps about its own value at step 0,
                    t = 10 and t = 100 (how long the slow layer holds what it has)
Python 3 with numpy and PyPhi 2.0 (pip install --pre pyphi).
"""
import os

os.environ["PYPHI_WELCOME_OFF"] = "1"
os.environ["PYPHI_AGENT_NOTE_OFF"] = "1"
import numpy as np  # noqa: E402
import pyphi  # noqa: E402

pyphi.config.PROGRESS_BARS = False  # noqa
E_SLOW = 0.005


def states(n):
    return [tuple((i >> k) & 1 for k in range(n)) for i in range(2 ** n)]


def design(name, e, w=0.05):
    """Return (number of units, function: state -> chance each unit is 1 next)."""
    flip = lambda v, eps: (1 - eps) * v + eps * (1 - v)
    if name == "loop alone":
        return 3, lambda s: [flip(s[2], e), flip(s[0], e), flip(s[1], e)]
    if name == "memory detached":
        return 4, lambda s: [flip(s[2], e), flip(s[0], e), flip(s[1], e), flip(s[3], E_SLOW)]
    if name == "memory writes":
        return 4, lambda s: [flip(s[2], e), flip(s[0], e), flip(s[1], e), flip((1 - w) * s[3] + w * s[0], E_SLOW)]
    if name == "two-way":
        return 4, lambda s: [flip(s[2] ^ s[3], e), flip(s[0], e), flip(s[1], e), flip((1 - w) * s[3] + w * s[0], E_SLOW)]
    raise KeyError(name)


def matrices(n, f):
    S = states(n)
    node = np.array([f(s) for s in S], dtype=float)
    P = np.zeros((2 ** n, 2 ** n))
    for i in range(2 ** n):
        for j, t in enumerate(S):
            P[i, j] = np.prod([node[i, k] if t[k] else 1 - node[i, k] for k in range(n)])
    return node, P, S


def mi(joint):
    px, py = joint.sum(1, keepdims=True), joint.sum(0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        return float(np.where(joint > 0, joint * np.log2(joint / (px * py)), 0).sum())


def loop_memory(P, S, t):
    """bits the loop units (0, 1, 2) at step t keep about the loop units at step 0."""
    Pt = np.linalg.matrix_power(P, t)
    J = np.zeros((8, 8))
    for i, s in enumerate(S):
        for j, u in enumerate(S):
            J[s[0] + 2 * s[1] + 4 * s[2], u[0] + 2 * u[1] + 4 * u[2]] += Pt[i, j] / len(S)
    return mi(J)


def m_info(P, S, t, src):
    """bits unit M (index 3) at step t carries about unit `src` at step 0."""
    Pt = np.linalg.matrix_power(P, t)
    J = np.zeros((2, 2))
    for i, s in enumerate(S):
        for j, u in enumerate(S):
            J[s[src], u[3]] += Pt[i, j] / len(S)
    return mi(J)


def main():
    print("017b: a two-layer body (fast noisy ring + slow memory unit), PyPhi", pyphi.__version__)
    print(f"slow layer noise {E_SLOW} per step; w = chance per step that M is overwritten by loop unit A\n")
    print(f"{'design':<24}{'e_fast':>7}{'phi(system)':>13}{'phi(loop)':>11}{'loop keeps t=10':>17}{'M writes':>10}{'M keeps t=10':>14}{'t=100':>8}")
    rows = [("loop alone", 0), ("memory detached", 0), ("memory writes", 0.05), ("memory writes", 0.005),
            ("two-way", 0.05), ("two-way", 0.005)]
    for e in (0.0, 0.05, 0.1, 0.2):
        for name, w in rows:
            n, f = design(name, e, w)
            node, P, S = matrices(n, f)
            sub = pyphi.Substrate(tpm=node)
            ps, pl = [], []
            for s in S:
                try:
                    ps.append(pyphi.analyze(sub, s, compute="sia").phi)
                    if n == 4:
                        pl.append(pyphi.analyze(sub, s, subset=(0, 1, 2), compute="sia").phi)
                except pyphi.exceptions.StateUnreachableError:
                    pass
            phl = sum(pl) / len(pl) if pl else sum(ps) / len(ps)
            label = name + (f" (w={w})" if w else "")
            if n == 4:
                m = f"{m_info(P, S, 1, 0):>10.3f}{m_info(P, S, 10, 3):>14.3f}{m_info(P, S, 100, 3):>8.3f}"
            else:
                m = f"{'':>10}{'':>14}{'':>8}"
            print(f"{label:<24}{e:>7.2f}{sum(ps) / len(ps):>13.4f}{phl:>11.4f}{loop_memory(P, S, 10):>17.3f}{m}", flush=True)
        print()


if __name__ == "__main__":
    main()
