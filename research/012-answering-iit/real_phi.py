"""012, part 2: real integrated information with PyPhi (the IIT team's library).

Same seven circuits as integration.py, 6 binary nodes each, each analysed in the
state it reaches one step after the state (1,0,1,1,0,0) (so the state is reachable,
which IIT requires) with PyPhi 2.0 under IIT 4.0 (its default) and,
for comparison, IIT 3.0. Reports the system-level integrated information phi of
the whole 6-node system, and the reason PyPhi gives when it is zero.
Needs: pip install --pre pyphi  (PyPhi 2.0; the 1.x releases do not run on Python 3.13)
Run:   python real_phi.py > results_real_phi.txt   (or name circuits to run only those)
"""
import itertools
import os
import time

os.environ.setdefault("PYPHI_WELCOME_OFF", "1")
os.environ.setdefault("PYPHI_AGENT_NOTE_OFF", "1")
import sys

import numpy as np
import pyphi

pyphi.config.PROGRESS_BARS = False

N = 6
CIRCUITS = {
    "feed-forward chain": lambda s: (0,) + s[:-1],
    "two separate loops": lambda s: (s[2], s[0], s[1], s[5], s[3], s[4]),
    "one ring": lambda s: (s[5],) + s[:-1],
    "hub and spokes": lambda s: (s[1] ^ s[2] ^ s[3] ^ s[4] ^ s[5],) + tuple(s[0] ^ s[i] for i in range(1, N)),
    "dense recurrent (XOR of 3)": lambda s: tuple(s[(i + 1) % N] ^ s[(i + 2) % N] ^ s[(i + 4) % N] for i in range(N)),
    "dense recurrent (majority of 3)": lambda s: tuple(int(s[(i + 1) % N] + s[(i + 2) % N] + s[(i + 4) % N] >= 2) for i in range(N)),
    "self-loops only (6 memories)": lambda s: s,
}
SEED = (1, 0, 1, 1, 0, 0)


def substrate(step):
    tpm = np.zeros((2 ** N, N))
    for idx in range(2 ** N):                     # little-endian state order, as PyPhi expects
        s = tuple((idx >> i) & 1 for i in range(N))
        tpm[idx] = step(s)
    return pyphi.Substrate(tpm=tpm)


def main():
    print(f"012 part 2: system integrated information (phi) with PyPhi {pyphi.__version__}\n")
    print(f"{'circuit':<34}{'state':>20}{'IIT 4.0 phi':>12}{'IIT 3.0 phi':>12}   seconds")
    names = sys.argv[1:] or list(CIRCUITS)
    for name in names:
        step = CIRCUITS[name]
        sub = substrate(step)
        STATE = tuple(int(x) for x in step(SEED))
        t = time.time()
        r4 = pyphi.analyze(sub, STATE, compute="sia")
        try:
            r3 = pyphi.analyze(sub, STATE, compute="sia", formalism="IIT_3_0")
            p3 = f"{float(r3.phi):12.4f}"
        except Exception as e:                    # report, do not hide
            p3 = f"{'error':>12}"
            print(f"  IIT 3.0 failed for {name}: {type(e).__name__}: {str(e)[:120]}")
        print(f"{name:<34}{str(STATE):>20}{float(r4.phi):>12.4f}{p3}   {time.time() - t:6.1f}")
        if float(r4.phi) == 0 and getattr(r4, "reasons", None):
            print(f"  why zero (IIT 4.0): {str(r4.reasons)[:160]}")


if __name__ == "__main__":
    main()
