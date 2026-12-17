"""Open problem 8: hallucination, and knowing when to say "I don't know".

Ji et al. (ACM Computing Surveys, arXiv:2202.03629): generation "is prone to
hallucinate unintended text". Kalai, Nachum, Vempala and Zhang (2025,
arXiv:2509.04664): hallucinations "persist even in state-of-the-art systems"
because "the training and evaluation procedures reward guessing over
acknowledging uncertainty". They also argue that facts seen only once in
training cannot be learned reliably, so a model that always answers must err
on them.

World: 2,000 people, each with a true birthday (one of 365 days). She hears
6,000 mentions over her life; who is mentioned follows a long tail (a few are
mentioned often, most rarely or never), and 10% of mentions are wrong
(rumours). Then she is asked about all 2,000.
Every worker has the same memory budget, 9,000 numbers, split two ways:
  belief     a compressed table (people share slots by a hash), each slot
             keeping its two most-heard birthdays with counts (Misra-Gries);
             like knowledge baked into weights, it can mix up people who share
             a slot. A slot costs 4 numbers.
  episodes   lived moments kept exactly: who, what was said (varied keep, as
             in open problem 1). A moment costs 2 numbers.
  Split: guesser and threshold all belief (2,250 slots); lived moments only
  all episodes (4,500); Hadiya tunes her own split ("mix" = share of the
  budget given to belief, 0 to 0.97) on the tuning seeds.
Workers:
  guesser       always answers from belief (what accuracy-only tests reward)
  threshold     answers from belief only if its top birthday is at least a
                tuned share of the slot and heard at least a tuned number of
                times; else "I don't know" (the standard confidence rule)
  episodes only answers only from lived moments that agree; else "I don't know"
  Hadiya        "I remember" first: answers from agreeing lived moments; if she
                has none, falls back on belief only under a tuned, stricter
                threshold; else "I don't know"
Scoring as Kalai et al. suggest: +1 right, 0 for "I don't know", -k wrong.
k = 0 is plain accuracy; k = 1 and k = 3 penalise confident errors.
Settings tuned per k on seeds 0-9; scored on 10-39.
Python 3, standard library only:  python hallucination.py > results.txt
"""
import math
import random

N, DAYS, MENTIONS, WRONG = 2000, 365, 6000, 0.10
BUDGET = 9000  # numbers of memory; a belief slot costs 4 (two birthdays, two counts), a lived moment 2
SPLIT = {"guesser": (2250, 0), "threshold": (2250, 0), "episodes": (0, 4500), "hadiya": (1500, 1500)}


def life(seed):
    rng = random.Random(seed)
    truth = [rng.randrange(DAYS) for _ in range(N)]
    weights = [1 / (i + 1) ** 1.1 for i in range(N)]
    order = list(range(N)); rng.shuffle(order)
    total = sum(weights); cum = []
    acc = 0
    for w in weights:
        acc += w / total; cum.append(acc)
    mentions = []
    import bisect
    for _ in range(MENTIONS):
        person = order[min(N - 1, bisect.bisect_left(cum, rng.random()))]
        said = truth[person] if rng.random() > WRONG else rng.randrange(DAYS)
        mentions.append((person, said))
    salt = rng.randrange(1 << 30)
    return truth, mentions, salt


LIVES = {}


def split_of(worker, p):
    if worker == "hadiya":
        m = p["mix"]
        return (int(m * BUDGET / 4), int((1 - m) * BUDGET / 2))
    return SPLIT[worker]


def memories(seed, split):
    key = (seed, split)
    if key in LIVES:
        return LIVES[key]
    SLOTS, EPISODES = split
    truth, mentions, salt = life(seed)
    rng = random.Random(seed + 5)
    # belief: hashed slots, Misra-Gries with 2 counters each
    slots = [dict() for _ in range(max(1, SLOTS))]
    for person, said in mentions:
        if SLOTS == 0:
            break
        s = slots[hash((person, salt)) % SLOTS]
        if said in s:
            s[said] += 1
        elif len(s) < 2:
            s[said] = 1
        else:
            for k in list(s):
                s[k] -= 1
                if s[k] == 0:
                    del s[k]
    # episodes: reservoir (a varied, random keep)
    keep = []
    for i, m in enumerate(mentions):
        if len(keep) < EPISODES:
            keep.append(m)
        else:
            j = rng.randrange(i + 1)
            if j < EPISODES:
                keep[j] = m
    epi = {}
    for person, said in keep:
        epi.setdefault(person, []).append(said)
    seen = {}
    for person, _ in mentions:
        seen[person] = seen.get(person, 0) + 1
    LIVES[key] = (truth, slots, epi, salt, seen)
    return LIVES[key]


def answer(worker, p, person, slots, epi, salt):
    s = slots[hash((person, salt)) % len(slots)]
    belief, share, count = None, 0.0, 0
    if s:
        belief = max(s, key=s.get)
        count = s[belief]
        share = count / sum(s.values())
    if worker == "guesser":
        return belief if belief is not None else 0
    if worker == "threshold":
        return belief if belief is not None and share >= p["share"] and count >= p["n"] else None
    ep = epi.get(person)
    if ep:
        best = max(set(ep), key=ep.count)
        if ep.count(best) >= p.get("agree", 1) and ep.count(best) / len(ep) > 0.5:
            return best
    if worker == "episodes":
        return None
    return belief if belief is not None and share >= p["share"] and count >= p["n"] else None


def run(worker, p, seed, k):
    truth, slots, epi, salt, _ = memories(seed, split_of(worker, p))
    score = right = wrong = idk = 0
    for person in range(N):
        a = answer(worker, p, person, slots, epi, salt)
        if a is None:
            idk += 1
        elif a == truth[person]:
            right += 1; score += 1
        else:
            wrong += 1; score -= k
    return score / N, right / N, wrong / N, idk / N


GRID = {
    "guesser": [{}],
    "threshold": [{"share": sh, "n": n} for sh in (0, 0.5, 0.6, 0.75, 0.9, 1.0) for n in (1, 2, 3, 5, 8, 13)],
    "episodes": [{"agree": a} for a in (1, 2, 3)],
    "hadiya": [{"mix": m, "agree": a, "share": sh, "n": n} for m in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 0.97) for a in (1, 2)
               for sh in (0.5, 0.75, 0.9, 1.0, 2.0) for n in (1, 2, 3, 5, 8, 13)],
}
NAMES = {"guesser": "always guesses", "threshold": "confidence threshold", "episodes": "lived moments only",
         "hadiya": "Hadiya: I remember, else strict belief"}


def main():
    print("Open problem 8: hallucination (2,000 people, 6,000 mentions, 10% rumours; tuned per k on seeds 0-9; scored on 10-39)")
    truth, slots, epi, salt, seen = memories(0, SPLIT["threshold"])
    once = sum(1 for v in seen.values() if v == 1) / N
    never = 1 - len(seen) / N
    print(f"sanity: seed 0, people heard of exactly once: {once:.3f}; never: {never:.3f}. "
          f"Kalai et al.'s argument says an always-answering learner errs on roughly the once-heard share at least.\n")
    for k in (0, 1, 3):
        print(f"score = right - {k} x wrong")
        best = {}
        for w, g in GRID.items():
            sc = [sum(run(w, p, s, k)[0] for s in range(10)) / 10 for p in g]
            best[w] = g[max(range(len(g)), key=lambda i: sc[i])]
        held = {w: [run(w, best[w], s, k) for s in range(10, 40)] for w in GRID}
        ref = [h[0] for h in held["threshold"]]
        print(f"  {'worker':<40}{'score':>8}{'right':>8}{'wrong':>8}{'I dont know':>13}{'vs threshold':>22}   settings")
        for w in GRID:
            v = held[w]
            d = [a[0] - b for a, b in zip(v, ref)]
            dm = sum(d) / 30
            se = math.sqrt(sum((x - dm) ** 2 for x in d) / 29 / 30)
            cmp = "" if w == "threshold" else f"{dm:+.4f} (se {se:.4f})"
            m = [sum(x[i] for x in v) / 30 for i in range(4)]
            print(f"  {NAMES[w]:<40}{m[0]:8.4f}{m[1]:8.4f}{m[2]:8.4f}{m[3]:13.4f}{cmp:>22}   {best[w]}")
        print()


if __name__ == "__main__":
    main()
