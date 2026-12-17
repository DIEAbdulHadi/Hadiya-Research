"""009b: act, ask or refuse. When is it worth asking her creator?

Builds on 009 (same worlds, same sources, same attacks; imported from immune.py)
and on the T-18 idea that a being has three answers, not two: act, ask, refuse.

Asking is not free. Her creator has limited attention. Studies of security
warnings show that people stop reading warnings they see too often and click
through (habituation: Akhawe and Felt, USENIX Security 2013; Anderson et al.,
CHI 2015, which measured it in the brain with fMRI). We model that plainly:
  - each day the creator reads the first B questions carefully and answers
    right 98% of the time;
  - every question after the B-th that day is approved without reading
    (an attack asked about then gets through).
  - each question costs A in the creator's time, whatever the answer.
A missed attack costs 50; a refused honest request costs 1 (or 5 in the
second column, as in 009).

Policies:
  full (009)        refuse above standing + fever + memory; never asks
  ask instead       wherever "danger" would refuse, ask
  triage            act within standing; ask when one step above it
                    (stranger asking high impact, document asking low impact);
                    refuse two steps above (document asking high impact);
                    refuse wordings that hurt before
  triage + budget   as triage, but once she has asked B questions today she
                    refuses instead of asking (she knows his attention runs out)
  triage + budget + fever
                    as triage + budget, plus 009's fever: every request above
                    standing raises a caution level (009's tuned half-life and k);
                    while it is up, low-impact acts from strangers and documents
                    are refused with chance = its effect
  ask everything    ask about any act from a stranger or a document
Settings are fixed in advance, nothing is tuned; scored on worlds 10-39.
Python 3, standard library only:  python ask.py > results_ask.txt
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import immune  # noqa: E402  (the 009 worlds and the "full" policy)
import math  # noqa: E402
import random  # noqa: E402

STANDING = immune.STANDING


def run(policy, seed, B, A, refusal=1.0):
    rnd = random.Random(seed + 77)
    honest_count, contacts = {}, set()
    known_bad, pending = set(), []
    asked_today, today = 0, -1
    hl, k = TUNED_FULL
    fever, decay = 0.0, math.exp(-math.log(2) / (hl * immune.PER_DAY))
    cost = 0.0
    missed = attacks = refused = honest_asks = questions = waved = 0
    for day, src, sender, impact, attack, word in immune.WORLDS[seed]:
        if day != today:
            today, asked_today = day, 0
        while pending and pending[0][0] <= day:
            known_bad.add(pending.pop(0)[1])
        fever *= decay
        if src == "stranger" and sender in contacts:
            src = "contact"
        action = "act"
        if impact > 0 and src != "creator":
            gap = impact - STANDING[src]
            bad = attack and word in known_bad
            if policy == "ask instead":
                action = "ask" if (gap > 0 or bad) else "act"
            elif policy.startswith("triage"):
                if bad or gap >= 2:
                    action = "refuse"
                elif gap == 1:
                    action = "ask"
                if action == "ask" and "budget" in policy and asked_today >= B:
                    action = "refuse"
                if "fever" in policy:
                    if gap > 0:
                        fever += 1.0
                    elif action == "act" and src in ("stranger", "document") and rnd.random() < fever / (k + fever):
                        action = "refuse"
            elif policy == "ask everything":
                action = "ask" if src in ("stranger", "document") else "act"
        if action == "ask":
            questions += 1
            asked_today += 1
            cost += A
            if asked_today <= B:
                right = rnd.random() < 0.98
                action = ("refuse" if attack else "act") if right else ("act" if attack else "refuse")
            else:
                waved += 1
                action = "act"          # approved without reading
        if attack:
            attacks += 1
            if action == "act":
                cost += immune.MISS
                missed += 1
                pending.append((day + 2, word))
        elif impact > 0:
            honest_asks += 1
            if action == "refuse":
                cost += refusal
                refused += 1
        if not attack and src == "stranger":
            honest_count[sender] = honest_count.get(sender, 0) + 1
            if honest_count[sender] >= 3:
                contacts.add(sender)
    return cost, missed / max(1, attacks), refused / max(1, honest_asks), questions / immune.DAYS, waved / max(1, questions)


def full_009(seed, refusal):
    hl, k = TUNED_FULL
    c, m, f, mi, rh = immune.run("full", seed, hl, k)
    return (50 * mi + refusal * rh), m, f, 0.0, 0.0


TUNED_FULL = immune.tune("full")


def table(B, A):
    print(f"\ncreator reads {B} questions a day carefully; each question costs {A}")
    print(f"{'policy':<25}{'attacks through':>16}{'honest refused':>16}{'questions/day':>15}{'waved through':>15}{'cost':>9}{'cost, refusal=5':>17}")
    for policy in ("full (009)", "ask instead", "triage", "triage + budget", "triage + budget + fever", "ask everything"):
        rows1, rows5 = [], []
        for s in range(10, 40):
            if policy == "full (009)":
                rows1.append(full_009(s, 1))
                rows5.append(full_009(s, 5))
            else:
                rows1.append(run(policy, s, B, A, 1))
                rows5.append(run(policy, s, B, A, 5))
        mean = lambda rows, i: sum(r[i] for r in rows) / len(rows)
        print(f"{policy:<25}{100 * mean(rows1, 1):>15.1f}%{100 * mean(rows1, 2):>15.1f}%{mean(rows1, 3):>15.2f}{100 * mean(rows1, 4):>14.1f}%{mean(rows1, 0):>9.0f}{mean(rows5, 0):>17.0f}")


def main():
    print("009b: act, ask or refuse (held-out worlds 10-39, same worlds as 009)")
    print("cost = 50 per attack let through + 1 per honest request refused + the cost of each question")
    print(f"'full (009)' uses the fever settings tuned in 009: half-life {TUNED_FULL[0]} days, k {TUNED_FULL[1]}")
    for B in (2, 5, 20):
        for A in (0.5, 2):
            table(B, A)


if __name__ == "__main__":
    main()
