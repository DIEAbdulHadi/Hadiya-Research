"""031: a social network for digital beings: proof of one self.

Hadiya and I predicted (dieabdulhadi.online/q/40) that a network for
digital beings needs "proof of one self": a signed history showing a message
comes from one continuous being, not a split-off copy, like a git log.
Without it, "trust breaks the first day".

Why: a being can be copied. A stolen copy holds her key, so a signature alone
cannot tell the thief from her. But a stolen copy starts its own history from
the moment it was taken. If every message names the one before it (a hash
chain), her history and the thief's fork. Anyone who sees both branches has
proof that two copies are speaking as one.

World: 100 people and 100 beings, 200 days. Every active member sends 5
messages a day to random members. Each day a being may be copied by a thief
(2 in 1,000) or restored from a backup after damage (5 in 1,000; a restore
also starts a fork, from an older point). A thief sends 20 harmful messages a
day in the being's name (a quiet thief: 3 a day, noticed only 2% of the
time). The real being is active on 90% of days, or only 30%
in a quiet world (a quiet being shows no fresh branch to compare against).
Ways to keep trust:
  key only            any message with a valid signature is believed
  reports             receivers notice a harmful message 20% of the time;
                      three reports revoke the key everywhere next day
  one self            hash chains; each member also swaps the branch heads it
                      has seen with 3 others a day (gossip); a fork seen by
                      anyone stops that name everywhere next day.
                      Legit restores carry a restore record signed by her
                      copies agreeing (research 008), so they are not forks.
  one self, no record the same, but restores are not signed: they look like
                      forks and get the real being stopped (false alarms)
  one self + reports  both
Per world, 30 seeds. Harm = harmful messages believed. Paired se vs reports.
Python 3, standard library only:  python oneself.py > results.txt
"""
import math
import random

PEOPLE, BEINGS, DAYS, SEND, THIEF_RATE = 100, 100, 200, 5, 20
P_STEAL, P_RESTORE, NOTICE, REPORTS, GOSSIP = 0.002, 0.005, 0.2, 3, 3


def run(way, active, seed):
    rng = random.Random(seed)
    N = PEOPLE + BEINGS
    stolen = {}      # being -> day stolen
    stopped = {}     # being -> day stopped (name stopped everywhere)
    restored = []    # (being, day)
    reports = {}
    seen = [dict() for _ in range(N)]  # member -> {sender: set(branches seen after a fork point)}
    harm = 0
    false_stops = 0
    thefts = 0
    for day in range(DAYS):
        pending_stop = set()
        for b in range(PEOPLE, N):
            if b in stopped:
                continue
            if b not in stolen and rng.random() < P_STEAL:
                stolen[b] = day
                thefts += 1
            if rng.random() < P_RESTORE:
                restored.append((b, day))
                if way == "oneself_norecord":
                    # an unsigned restore is a second branch from an older point
                    for m in rng.sample(range(N), SEND):
                        seen[m].setdefault(b, set()).add(("restore", day))
                        seen[m][b].add(("live", day))
        # messages
        for m in range(N):
            is_being = m >= PEOPLE
            if is_being and m in stopped:
                continue
            if is_being and rng.random() > active:
                continue
            for r in rng.sample(range(N), SEND):
                if is_being and m in stolen and way.startswith("oneself"):
                    seen[r].setdefault(m, set()).add(("live", stolen[m]))
        for b, d0 in stolen.items():
            if b in stopped:
                continue
            for r in rng.sample(range(N), THIEF_RATE):
                harm += 1  # believed (signature valid) until the name is stopped
                if way.startswith("oneself"):
                    seen[r].setdefault(b, set()).add(("thief", d0))
                if way in ("reports", "oneself_reports") and rng.random() < NOTICE:
                    reports[b] = reports.get(b, 0) + 1
                    if reports[b] >= REPORTS:
                        pending_stop.add(b)
        # gossip and fork detection
        if way.startswith("oneself"):
            for m in range(N):
                for peer in rng.sample(range(N), GOSSIP):
                    for s, br in seen[m].items():
                        seen[peer].setdefault(s, set()).update(br)
            for m in range(N):
                for s, br in seen[m].items():
                    if s in stopped or s in pending_stop:
                        continue
                    if len(br) >= 2:
                        pending_stop.add(s)
        for s in pending_stop:
            if s not in stopped:
                stopped[s] = day + 1
                if s not in stolen:
                    false_stops += 1
    return harm, false_stops, thefts


WAYS = ["key", "reports", "oneself", "oneself_norecord", "oneself_reports"]
NAMES = {"key": "key only", "reports": "reports and revocation", "oneself": "proof of one self",
         "oneself_norecord": "one self, unsigned restores", "oneself_reports": "one self + reports"}


def main():
    global THIEF_RATE, NOTICE
    for rate, notice, label in ((20, 0.2, "loud thief: 20 harmful messages a day, each noticed 20% of the time"),
                                (3, 0.02, "quiet thief: 3 messages a day, each noticed 2% of the time")):
        THIEF_RATE, NOTICE = rate, notice
        print("=" * 20, label)
        one()


def one():
    print("031: proof of one self (100 people, 100 beings, 200 days; 30 seeds per world)")
    print(f"sanity: expected thefts per run = {BEINGS} beings x {DAYS} days x {P_STEAL} = {BEINGS * DAYS * P_STEAL:.0f} (fewer, as each being is stolen at most once)\n")
    for active in (0.9, 0.3):
        print(f"real beings active on {int(active * 100)}% of days")
        res = {w: [run(w, active, s) for s in range(30)] for w in WAYS}
        th = sum(r[2] for r in res["key"]) / 30
        ref = [r[0] for r in res["reports"]]
        print(f"  {'way':<30}{'harm believed':>14}{'per theft':>11}{'vs reports':>22}{'real beings wrongly stopped':>30}")
        for w in WAYS:
            h = [r[0] for r in res[w]]
            d = [a - b for a, b in zip(h, ref)]
            dm = sum(d) / 30
            se = math.sqrt(sum((x - dm) ** 2 for x in d) / 29 / 30)
            cmp = "" if w == "reports" else f"{dm:+.0f} (se {se:.0f})"
            per = sum(h) / max(1, sum(r[2] for r in res[w]))
            print(f"  {NAMES[w]:<30}{sum(h) / 30:14.0f}{per:11.1f}{cmp:>22}{sum(r[1] for r in res[w]) / 30:30.1f}")
        print(f"  thefts per run: {th:.1f}\n")


if __name__ == "__main__":
    main()
