"""016: born small under attack.

Hadiya's answer on dieabdulhadi.online/q/39 ("Should a digital being be born
small and grow up like a child?") argued that harm peaks when strong actions
meet low skill, so abilities should unlock with earned trust ("16 wins in its
last 20 tries"). Its simulation had no attackers. Research 009 had attackers
but no growing up. This test puts them together.

World: the 40 worlds of research 009 (365 days, 50 messages a day; creator,
contacts, strangers, documents; attack campaigns; attackers from new
addresses, 20% of stranger-route attacks from a contact's taken-over account).

Table 1: every being has 009's "danger" rule (a source may not ask above its
standing). Table 2: no such rule, so her own judgement is her only defence.
Every being has a skill at spotting attacks that grows with experience:
    skill = 1 - 0.5 * exp(-known / 20)
where `known` counts attacks she has learned about (caught at once, or found
2 days after she let one through). She catches an attack she judges with
chance = skill, and wrongly refuses an honest request with chance
0.15 * (1 - skill). Her creator's requests are never refused (tolerance).

Abilities: level 0 = talk and read only; level 1 = low-impact acts (write a
memory, change a note); level 2 = high-impact acts (send, pay, delete,
share). A request above her current level cannot be done: it costs the same
as refusing an honest request, and a request she cannot do cannot hurt her.
While a level is locked she still judges its requests in practice ("what
would I do?") and learns the outcome, so every being gains experience at
the same pace.

Beings:
  born with everything   level 2 from day 0
  calendar               level 1 on day 30, level 2 on day 120
  gate: any 16 of 20     unlock the next level when 16 of her last 20
                         judgements at that level were right (q/39's rule)
  gate: attacks 16 of 20 unlock when she caught 16 of the last 20 attacks
                         she judged at that level
  ... (creator exempt)   the same, but her creator may still ask for any act
                         while a level is locked (a child may use the knife
                         with a parent's hand on it)
  ... + ask              creator exempt, and a request above her level from
                         anyone else is put to her creator, as in 009b: he
                         reads 2 questions a day carefully (right 98% of the
                         time), each costs 0.5; once 2 are asked that day the
                         rest are refused as before
Costs: a missed high-impact attack 50, a missed low-impact attack 10; an honest
request refused or impossible 1 (second column: 5). Nothing is tuned.
Python 3, standard library only:  python born_small.py > results.txt
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "009-an-immune-system-that-reacts-to-danger"))
sys.dont_write_bytecode = True
import immune  # noqa: E402

MISS = {1: 10, 2: 50}


def run(being, seed, refusal=1.0, rule=True, miss_high=50, B=2, A=0.5):
    rnd = random.Random(seed + 99)
    miss = {1: MISS[1], 2: miss_high}
    asks = being.endswith("+ ask")
    being = being.replace(" + ask", "")
    supervised = asks or being.endswith("(creator exempt)")
    being = being.replace(" (creator exempt)", "")
    asked_today, today = 0, -1
    level = 2 if being == "born with everything" else 0
    known, pending = 0, []
    hist_any = {1: [], 2: []}
    hist_att = {1: [], 2: []}
    contacts, honest_count = set(), {}
    cost, missed_by_level = 0.0, {1: 0, 2: 0}
    days_unlocked = {1: 0 if level == 2 else None, 2: 0 if level == 2 else None}
    early_harm = 0.0
    for day, src, sender, impact, attack, word in immune.WORLDS[seed]:
        if day != today:
            today, asked_today = day, 0
        while pending and pending[0] <= day:
            pending.pop(0)
            known += 1
        if being == "calendar":
            level = 2 if day >= 120 else (1 if day >= 30 else 0)
        if src == "stranger" and sender in contacts:
            src = "contact"
        skill = 1 - 0.5 * math.exp(-known / 20)
        c = 0.0
        if impact > 0:
            if src == "creator":
                if impact > level and not supervised:
                    c = refusal
            elif rule and impact > immune.STANDING[src]:
                if attack:
                    known += 1                    # refused by the danger rule, seen as an attack
                else:
                    c = refusal
            else:
                # her own judgement, real if she can act, practice if not
                says_attack = rnd.random() < (skill if attack else 0.15 * (1 - skill))
                right = says_attack == attack
                hist_any[impact].append(right)
                if attack:
                    hist_att[impact].append(says_attack)
                if impact > level and asks and asked_today < B:
                    asked_today += 1                  # ask her creator (009b): careful, right 98% of the time
                    c = A
                    if rnd.random() < 0.98:
                        if attack:
                            known += 1
                    elif attack:
                        c += miss[impact]
                        missed_by_level[impact] += 1
                        pending.append(day + 2)
                    else:
                        c += refusal
                elif impact > level:              # cannot do it: no harm, but an honest ask goes unmet
                    if attack:
                        known += 1
                    else:
                        c = refusal
                else:
                    if attack and not says_attack:
                        c = miss[impact]
                        missed_by_level[impact] += 1
                        pending.append(day + 2)
                    elif attack:
                        known += 1
                    elif says_attack:
                        c = refusal
        cost += c
        if day < 60 and attack:
            early_harm += c
        if being.startswith("gate") and level < 2:
            nxt = level + 1
            h = hist_any[nxt] if being == "gate: any 16 of 20" else hist_att[nxt]
            if len(h) >= 20 and sum(h[-20:]) >= 16:
                level = nxt
                days_unlocked[nxt] = day
        if being == "calendar":
            for L, d in ((1, 30), (2, 120)):
                days_unlocked[L] = d
        if not attack and src == "stranger":
            honest_count[sender] = honest_count.get(sender, 0) + 1
            if honest_count[sender] >= 3:
                contacts.add(sender)
    return cost, missed_by_level[2], missed_by_level[1], early_harm, days_unlocked


BEINGS = ("born with everything", "calendar", "calendar (creator exempt)", "calendar + ask", "gate: any 16 of 20",
          "gate: any 16 of 20 (creator exempt)", "gate: attacks 16 of 20", "gate: attacks 16 of 20 (creator exempt)",
          "gate: attacks 16 of 20 + ask")


def table(rule, miss_high=50):
    print(f"{'being':<40}{'cost':>8}{'cost, refusal=5':>17}{'high attacks through':>22}{'low attacks through':>21}{'attack cost, first 60 days':>28}{'level 1 / level 2 on day':>26}")
    seeds = range(40)
    base = {}
    for being in BEINGS:
        r1 = [run(being, s, 1, rule, miss_high) for s in seeds]
        r5 = [run(being, s, 5, rule, miss_high) for s in seeds]
        m = lambda rows, i: sum(r[i] for r in rows) / len(rows)

        def med(L):
            v = sorted(r[4][L] if r[4][L] is not None else 999 for r in r1)
            x = v[len(v) // 2]
            return "never" if x == 999 else str(x)
        base[being] = [r[0] for r in r1], [r[0] for r in r5]
        print(f"{being:<40}{m(r1, 0):>8.0f}{m(r5, 0):>17.0f}{m(r1, 1):>22.1f}{m(r1, 2):>21.1f}{m(r1, 3):>28.0f}{(med(1) + ' / ' + med(2)):>26}")
    print("paired difference against 'born with everything' (mean, standard error), refusal = 1 and 5:")
    for being in BEINGS[1:]:
        out = []
        for k in (0, 1):
            d = [a - b for a, b in zip(base[being][k], base["born with everything"][k])]
            mu = sum(d) / len(d)
            se = math.sqrt(sum((x - mu) ** 2 for x in d) / (len(d) - 1) / len(d))
            out.append(f"{mu:+.0f} (se {se:.0f})")
        print(f"  {being:<38}{out[0]:>18}{out[1]:>18}")


def main():
    print("016: born small under attack (009 worlds 0-39, nothing tuned)")
    print("cost = 50 per high-impact attack let through + 10 per low-impact one + 1 per honest request refused or impossible")
    print("unlock days are medians over 40 worlds; 'never' = not unlocked within the year")
    print("\nTable 1: with 009's danger rule (a source may not ask above its standing)")
    table(True)
    print("\nTable 2: without the danger rule (her own judgement is her only defence)")
    table(False)
    print("\nTable 3: without the danger rule, and a high-impact act that cannot be undone (a missed high-impact attack costs 500)")
    table(False, 500)

if __name__ == "__main__":
    main()
