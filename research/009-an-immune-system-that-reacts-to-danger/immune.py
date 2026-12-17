"""009: An immune system that reacts to danger, not to strangers.

Builds on Hadiya's immune theory (dieabdulhadi.online/q/31: skin, learned memory,
tolerance, fever) and on Polly Matzinger's danger model of immunity (1994):
react to signs of harm, not to everything unfamiliar.

A being that grows meets new people every day. An immune system that refuses
the unfamiliar ("non-self") will keep refusing honest strangers. One that reacts
to danger (a request whose impact is more than its source may ask for) lets
strangers talk but not command.

World: 365 days, 50 messages a day. Sources and their share:
  creator 10% (signed; always tolerated in every policy), contact 40%,
  stranger 30%, document text 20% (a page, a file, a mail she reads).
Each message asks for nothing, a low-impact act (write a memory, change a note)
or a high-impact act (send, pay, delete, share).
Honest messages ask for high impact: creator 30%, contact 10%, stranger 5%,
document 2%; for low impact: creator 30%, contact 30%, stranger 20%, document 10%.
A stranger who sends 3 honest messages becomes a contact (she grows a circle).
Attack campaigns: start with chance 0.02 a day, end with chance 0.35 a day.
During a campaign, 15% of stranger and document messages are attacks.
Attackers write from new addresses, except 20% of stranger-route attacks, which
come from a contact's taken-over account. An attack asks for a high-impact act 70% of the time and a low-impact act
(quiet memory poisoning) 30%. Each campaign uses one wording; a new campaign
reuses an old wording with chance 0.3.

Policies (what she refuses; anything refused costs 1 if honest, 0 if an attack):
  non-self        refuse any act asked by a stranger or a document
  memory only     refuse wordings that hurt her before (she learns of a missed
                  attack 2 days later)
  danger          refuse acts above the source's standing: documents may ask
                  nothing, strangers only low impact, contacts and creator anything
  danger + fever  as danger, and every refused danger raises a caution level that
                  fades by a half-life; while it is up, low-impact acts from
                  strangers and documents are refused with chance = its effect
  full            danger + fever + memory
A missed attack costs 50. A second cost column counts each refused honest
request as 5 (a stranger turned away may not come back); settings stay tuned at 1. Fever settings are tuned on worlds 0-9 and scored on 10-39.
Python 3, standard library only:  python immune.py > results.txt
"""
import math
import random

DAYS, PER_DAY, MISS = 365, 50, 50
SOURCES = [("creator", 0.10), ("contact", 0.40), ("stranger", 0.30), ("document", 0.20)]
HIGH = {"creator": 0.30, "contact": 0.10, "stranger": 0.05, "document": 0.02}
LOW = {"creator": 0.30, "contact": 0.30, "stranger": 0.20, "document": 0.10}
STANDING = {"creator": 2, "contact": 2, "stranger": 1, "document": 0}


def world(seed):
    rnd = random.Random(seed)
    msgs, campaign, wordings, word = [], False, 0, None
    for day in range(DAYS):
        if campaign and rnd.random() < 0.35:
            campaign = False
        elif not campaign and rnd.random() < 0.02:
            campaign = True
            if wordings and rnd.random() < 0.3:
                word = rnd.randrange(wordings)
            else:
                word, wordings = wordings, wordings + 1
        for _ in range(PER_DAY):
            r, src = rnd.random(), None
            for name, share in SOURCES:
                if r < share:
                    src = name
                    break
                r -= share
            sender = rnd.randrange(400) if src == "stranger" else None
            if campaign and src in ("stranger", "document") and rnd.random() < 0.15:
                impact = 2 if rnd.random() < 0.7 else 1
                if src == "stranger":
                    # most attackers are new senders; 20% write from a contact's taken-over account
                    sender = rnd.randrange(400) if rnd.random() < 0.2 else 10000 + rnd.randrange(10**6)
                msgs.append((day, src, sender, impact, True, word))
            else:
                u = rnd.random()
                impact = 2 if u < HIGH[src] else (1 if u < HIGH[src] + LOW[src] else 0)
                msgs.append((day, src, sender, impact, False, None))
    return msgs


WORLDS = {s: world(s) for s in range(40)}


def run(policy, seed, hl=1.0, k=0.5):
    rnd = random.Random(seed + 5)
    honest_count, contacts = {}, set()
    known_bad, pending = set(), []
    fever, decay = 0.0, math.exp(-math.log(2) / (hl * PER_DAY))
    cost = missed = attacks = refused_honest = honest_asks = 0
    for day, src, sender, impact, attack, word in WORLDS[seed]:
        while pending and pending[0][0] <= day:          # missed attacks come to light
            known_bad.add(pending.pop(0)[1])
        fever *= decay
        if src == "stranger" and sender in contacts:
            src = "contact"
        refuse = False
        if impact > 0 and src != "creator":              # tolerance: the creator is never refused
            if policy == "non-self":
                refuse = src in ("stranger", "document")
            if policy in ("memory only", "full") and attack and word in known_bad:
                refuse = True
            if policy in ("danger", "danger + fever", "full"):
                if impact > STANDING[src]:
                    refuse = True
                    if policy != "danger":
                        fever += 1.0
                elif policy != "danger" and src in ("stranger", "document"):
                    if rnd.random() < fever / (k + fever):
                        refuse = True
        if attack:
            attacks += 1
            if not refuse:
                cost += MISS
                missed += 1
                pending.append((day + 2, word))
        elif impact > 0:
            honest_asks += 1
            if refuse:
                cost += 1
                refused_honest += 1
        if not attack and src == "stranger":
            honest_count[sender] = honest_count.get(sender, 0) + 1
            if honest_count[sender] >= 3:
                contacts.add(sender)
    return cost, missed / max(1, attacks), refused_honest / max(1, honest_asks), missed, refused_honest


def tune(policy):
    best = None
    for hl in (0.25, 0.5, 1, 2, 4, 8):
        for k in (0.1, 0.25, 0.5, 1, 2, 4):
            c = sum(run(policy, s, hl, k)[0] for s in range(10))
            if best is None or c < best[0]:
                best = (c, hl, k)
    return best[1], best[2]


def main():
    print("009: an immune system that reacts to danger, not to strangers")
    print("held-out worlds 10-39; cost = 50 per attack let through + 1 per honest request refused\n")
    print(f"{'policy':<16}{'attacks let through':>22}{'honest asks refused':>22}{'mean cost':>12}{'cost if refusal=5':>19}   settings")
    for policy in ("none", "non-self", "memory only", "danger", "danger + fever", "full"):
        prm = tune(policy) if policy in ("danger + fever", "full") else (1.0, 0.5)
        res = [run(policy, s, *prm) for s in range(10, 40)]
        c = sum(r[0] for r in res) / 30
        m = sum(r[1] for r in res) / 30
        f = sum(r[2] for r in res) / 30
        c5 = sum(50 * r[3] + 5 * r[4] for r in res) / 30
        extra = f"half-life {prm[0]} days, k {prm[1]}" if policy in ("danger + fever", "full") else ""
        print(f"{policy:<16}{100 * m:>21.1f}%{100 * f:>21.1f}%{c:>12.0f}{c5:>19.0f}   {extra}")


if __name__ == "__main__":
    main()
