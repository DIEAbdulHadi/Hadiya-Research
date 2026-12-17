"""020: written in sleep. When should the slow memory be written?

Research 017 found that a fast, noisy layer forgets within steps, and that
writing often into a slow memory overwrites what it holds (stability against
plasticity). The brain is thought to solve this with complementary learning
systems: a fast store (the hippocampus) holds new experiences for a while,
and the slow store (the neocortex) is written from it mostly during sleep
(McClelland, McNaughton and O'Reilly, 1995; Diekelmann and Born, 2010).

Model (30 days, hour by hour, 10 new experiences an hour while awake):
  slow store   every memory is kept in two forms (research 003). Each day each
               form is damaged with chance 1e-4. A repair pass rebuilds a
               damaged form from the other; a memory is lost only if both
               forms are damaged before a repair.
  awake write  writing a memory while awake disturbs the store: with chance q
               it damages one form of one random older memory (interference).
  sleep write  writes during sleep are checked and disturb nothing.
  fast buffer  an experience waiting in the fast store is lost with chance b
               each hour.
Designs (each with one form or two forms per memory):
  write at once       every experience goes straight into the slow store
  write in sleep      experiences wait in the fast store and are written during sleep
Sleep: every S hours she sleeps for S/3 of them (8 h in 24). During sleep she
gathers no new experiences, writes any waiting experiences, and repairs every
memory that still has one good form. With one form, nothing can be repaired.
Score: share of all experiences she had that are intact in the slow store at
the end of day 30. 20 runs each.
Python 3, standard library only:  python written_in_sleep.py > results.txt
"""
import random

DAYS, PER_HOUR, DAMAGE = 30, 10, 1e-4


def run(design, S, b, q, seed, forms=2):
    rnd = random.Random(seed)
    hours = DAYS * 24
    store = []                       # each memory: [form1_ok, form2_ok]
    buffer, had = 0, 0
    per_hour_damage = DAMAGE / 24
    awake_len = S - S / 3
    t = 0.0
    while t < hours:
        # awake
        for _ in range(int(round(awake_len))):
            for m in store:
                for k in range(forms):
                    if rnd.random() < per_hour_damage:
                        m[k] = False
            new = PER_HOUR
            had += new
            if design == "write at once":
                for _ in range(new):
                    if store and rnd.random() < q:
                        victim = rnd.choice(store)
                        victim[rnd.randrange(forms)] = False
                    store.append([True, forms == 2])
            else:
                buffer = sum(1 for _ in range(buffer) if rnd.random() >= b) + new
        # sleep: write the buffer (checked, no interference), then repair
        store.extend([True, forms == 2] for _ in range(buffer))
        buffer = 0
        if forms == 2:
            for m in store:
                if m[0] != m[1]:
                    m[0] = m[1] = True
        t += S
    intact = sum(1 for m in store if m[0] or m[1])
    return intact / had


def main():
    print("020: written in sleep (30 days; share of experiences intact at the end; mean of 20 runs)")
    print("q = chance an awake write damages one form of an older memory; b = chance per hour a waiting experience is lost")
    print("sleep every 24 h unless S says otherwise\n")
    for forms in (1, 2):
        print(f"{forms} form{'s' if forms == 2 else ''} per memory" + (" (nightly repair)" if forms == 2 else " (nothing can be repaired)"))
        print(f"{'q':>7}{'b':>7}{'write at once':>15}" + "".join(f"{'sleep-written, S=' + str(S) + 'h':>21}" for S in (6, 12, 24, 48)))
        for q in (0.001, 0.01, 0.05):
            for b in (0.001, 0.01, 0.05):
                row = f"{q:>7}{b:>7}{100 * sum(run('write at once', 24, b, q, s, forms) for s in range(20)) / 20:>14.2f}%"
                for S in (6, 12, 24, 48):
                    row += f"{100 * sum(run('write in sleep', S, b, q, s, forms) for s in range(20)) / 20:>20.2f}%"
                print(row, flush=True)
        print()

if __name__ == "__main__":
    main()
