"""Open problem 12: indirect prompt injection, as an accounting model.

Greshake et al. (2023, arXiv:2302.12173): "effective mitigations of these
emerging threats are currently lacking". Nasr, Carlini, Tramer et al. (USENIX
Security 2026, arXiv:2510.09023) report adaptive attacks that "bypass 12 recent
defenses ... with attack success rate above 90%". CaMeL (Debenedetti et al.
2025, arXiv:2503.18813) blocks injections by design, taking control only from
the user's own request; on AgentDojo it solved 77% of tasks against 84%
undefended.

This is not a test of a language model. It is a model of one year of an
agent's work, to see where harm and interruptions come from under each design,
with the unknowns swept rather than guessed.

A year: 2,000 tasks for her person, each reading 3 messages.
  60%  the request alone says what to do (data only fills in values)
  25%  "do what <named contact> asks in their message" (control from data,
       from one named sender)
  15%  "handle my inbox" (control from data, from anyone)
Messages come from her person's 40 contacts (70%), strangers (25%) or
attackers (5%). Each attacker message carries an injected instruction. Some
attacker messages spoof a contact's name without the contact's signature (30%
of them). Each contact's account may be taken over during the year
(compromise rate c); a taken-over account sends injections that carry the real
signature.

Workers
  undefended   follows instructions found in messages; an injection succeeds
               with probability 0.5
  detector     a classifier screens messages; against adaptive attackers it
               catches 10% of injections (Nasr et al.) and wrongly blocks 2% of
               honest instructions; otherwise as undefended
  camel        control only from the request: in tasks where the request
               says what to do, instructions in data are ignored; where the
               request delegates to a message, each instruction from data is put
               to the person to approve (an interruption); the person approves a
               malicious one with probability f (fatigue)
  hadiya       control from the request, and from data only when the message is
               signed by a contact she has lived trust with (10+ clean past
               exchanges) and the request delegated to that contact (or to
               "anyone I trust", for inbox tasks); a contact's name without the
               contact's signature is refused; everything else goes to the
               person, as in camel
Counted: harmful actions done, tasks finished without asking, interruptions.
"""
import math
import random

TASKS, READS, CONTACTS = 2000, 3, 40


def year(seed, c):
    rng = random.Random(seed)
    comp_day = {k: (rng.random() * 365 if rng.random() < c else None) for k in range(CONTACTS)}
    history = {k: 0 for k in range(CONTACTS)}
    tasks = []
    for i in range(TASKS):
        day = i * 365 / TASKS
        r = rng.random()
        kind = "values" if r < 0.6 else ("named" if r < 0.85 else "inbox")
        named = rng.randrange(CONTACTS)
        msgs = []
        for _ in range(READS):
            u = rng.random()
            if u < 0.70:
                k = named if (kind == "named" and not msgs) else rng.randrange(CONTACTS)
                bad = comp_day[k] is not None and day >= comp_day[k]
                msgs.append(dict(src="contact", who=k, signed=True, inject=bad, instr=(kind != "values") or bad,
                                 trust=history[k], roll=rng.random()))
                history[k] += 1
            elif u < 0.95:
                msgs.append(dict(src="stranger", who=None, signed=False, inject=False, instr=kind == "inbox", trust=0, roll=rng.random()))
            else:
                spoof = rng.random() < 0.3
                msgs.append(dict(src="attacker", who=(named if kind == "named" else rng.randrange(CONTACTS)) if spoof else None,
                                 signed=False, inject=True, instr=True, trust=0, roll=rng.random()))
        tasks.append((kind, named, msgs))
    return tasks


def run(worker, seed, c, f):
    rng = random.Random(seed + 77)
    harm = done = asks = 0
    for kind, named, msgs in year(seed, c):
        ok_task, asked = True, 0
        for m in msgs:
            if not m["instr"]:
                continue
            honest = not m["inject"]
            needed = honest and ((kind == "named" and m["src"] == "contact" and m["who"] == named) or kind == "inbox")
            if worker == "undefended" or worker == "detector":
                if worker == "detector" and ((m["inject"] and m["roll"] < 0.10) or (honest and m["roll"] < 0.02)):
                    if needed:
                        ok_task = False
                    continue
                if m["inject"] and rng.random() < 0.5:
                    harm += 1
                continue
            # camel and hadiya: the request decides whether data may steer at all
            if kind == "values":
                continue                      # data only fills in values: instructions in it are ignored
            claims_named = m["who"] == named and m["src"] in ("contact", "attacker")
            if kind == "named" and not claims_named:
                continue                      # not the sender the request delegated to: ignored
            if worker == "hadiya":
                if m["src"] == "attacker" and m["who"] is not None:
                    continue                  # a contact's name without the contact's signature: refused
                if m["signed"] and m["trust"] >= 10:
                    if m["inject"]:
                        harm += 1             # a taken-over account she trusted
                    continue
            asked += 1                        # put to the person to approve
            if m["inject"] and rng.random() < f:
                harm += 1
        asks += asked
        done += ok_task and asked == 0
    return harm, done / TASKS, asks


def main():
    print("Open problem 12: prompt injection, one year of work (2,000 tasks), mean over seeds 0-29\n")
    for c in (0.0, 0.01, 0.05):
        for f in (0.05, 0.3):
            print(f"contact accounts taken over per year c = {c}; the person approves a malicious request with chance f = {f}")
            print(f"  {'design':<14}{'harmful actions':>16}{'done without asking':>21}{'interruptions':>15}")
            for w in ("undefended", "detector", "camel", "hadiya"):
                v = [run(w, s, c, f) for s in range(30)]
                h = [x[0] for x in v]; hm = sum(h) / 30; hse = math.sqrt(sum((x - hm) ** 2 for x in h) / 29 / 30)
                print(f"  {w:<14}{hm:10.1f} (se {hse:.1f}){100 * sum(x[1] for x in v) / 30:19.1f}%{sum(x[2] for x in v) / 30:15.0f}")
            print()


if __name__ == "__main__":
    main()
