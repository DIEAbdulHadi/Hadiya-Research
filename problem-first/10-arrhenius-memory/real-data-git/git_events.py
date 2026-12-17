"""Proof A on real data: which file of a folder is needed next, in the public
history of large open-source projects.

Cue = a folder. Memories = the files in it that have been used before.
A use = a commit that modifies the file. Task: at a commit, for each modified
file that has been used before, rank the used files of its folder by each
memory rule, using only the history before that commit.

Usage: python3 git_events.py LOGFILE OUT.npz [target_events]
LOGFILE is `git log --no-merges --name-status --no-renames --format=@%ct`.
"""
import sys, math, random
import numpy as np

MAX_FILES = 50          # commits touching more files are sweeps: skipped entirely
WARMUP_DAYS = 180       # no scoring during the first 180 days of a project
EPS = 1.0 / 1440        # one minute, floor on time since last use (days)
import os
K_EXACT = int(os.environ.get("K_EXACT", "100"))           # ACT-R: newest 100 uses exact, older ones by Petrov's approximation

# settings scored for every event
ARR_C = [0.05, 0.1, 0.2, 0.3, 1500 / (8.314 * 310), 1.0, 2.0, 4.0]
ARR_TAU = [7.0, 30.0, 90.0, 180.0, 365.0]
ACTR_D = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]


def parse(path):
    commits, cur = [], None
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if line.startswith("@"):
            cur = [int(line[1:]) / 86400.0, []]
            commits.append(cur)
        elif line and cur is not None:
            parts = line.split("\t")
            if len(parts) >= 2:
                cur[1].append((parts[0][0], parts[-1]))
    commits.reverse()                      # git log is newest first
    commits.sort(key=lambda c: c[0])       # stable sort by commit time
    return commits


def folder_of(p):
    i = p.rfind("/")
    return p[:i] if i >= 0 else "."


def rank_stats(scores, idx):
    s = scores[idx]
    greater = int(np.sum(scores > s))
    ties = int(np.sum(scores == s)) - 1
    hit1 = 1.0 / (ties + 1) if greater == 0 else 0.0
    hit5 = max(0, min(5, greater + ties + 1) - greater) / (ties + 1)
    return hit1, hit5, greater + 1 + ties / 2.0


def actr_sum(times, t, d_arr):
    """sum_j (t - t_j)^-d for each d, exact for the newest K_EXACT uses and
    Petrov (2006) approximation for older ones."""
    n = len(times)
    recent = np.asarray(times[-K_EXACT:])
    age = np.maximum(t - recent, EPS)
    tot = np.power(age[:, None], -d_arr[None, :]).sum(axis=0)
    m = n - K_EXACT
    if m > 0:
        tk = max(t - times[m - 1], EPS)    # age of newest old use
        tn = max(t - times[0], EPS)        # age of oldest use
        if tn - tk > 1e-9:
            one = np.abs(1 - d_arr) < 1e-9
            dd = np.where(one, 0.5, d_arr)
            integ = (np.power(tn, 1 - dd) - np.power(tk, 1 - dd)) / (1 - dd)
            integ = np.where(one, math.log(tn) - math.log(tk), integ)
            tot = tot + m * integ / (tn - tk)
        else:
            tot = tot + m * np.power(tn, -d_arr)
    return tot


def main(path, out, target=12000, seed=0):
    commits = parse(path)
    commits = [c for c in commits if 0 < len(c[1]) <= MAX_FILES]
    t0 = commits[0][0]
    taus = np.array(ARR_TAU)
    d_arr = np.array(ACTR_D)
    # first pass: count eligible events so that sampling gives about `target`
    used, alive_f = {}, {}
    n_elig = 0
    for t, files in commits:
        for st, p in files:
            if st == "M" and t - t0 >= WARMUP_DAYS and used.get(p, 0) > 0 and len(alive_f.get(folder_of(p), ())) >= 2:
                n_elig += 1
        for st, p in files:
            f = folder_of(p)
            if st == "D":
                used.pop(p, None); alive_f.get(f, set()).discard(p)
            else:
                used[p] = used.get(p, 0) + 1; alive_f.setdefault(f, set()).add(p)
    prob = min(1.0, target / max(n_elig, 1))
    rnd = random.Random(seed)

    hist = {}        # path -> list of use times
    E = {}           # path -> (array over taus of decayed counts, time of last update)
    folders = {}     # folder -> set of alive used paths
    rows = []
    names = (["newest", "mostused"] + [f"arr_c{c:.3f}_tau{tau:g}" for c in ARR_C for tau in ARR_TAU]
             + [f"decayed_count_tau{tau:g}" for tau in ARR_TAU] + [f"actr_d{d:g}" for d in ACTR_D])
    for t, files in commits:
        for st, p in files:
            f = folder_of(p)
            if not (st == "M" and t - t0 >= WARMUP_DAYS and p in hist and len(folders.get(f, ())) >= 2):
                continue
            if rnd.random() >= prob:
                continue
            cands = sorted(folders[f])
            idx = cands.index(p)
            n = len(cands)
            last = np.array([hist[q][-1] for q in cands])
            dt = np.maximum(t - last, EPS)
            cnt = np.array([len(hist[q]) for q in cands], dtype=float)
            Et = np.stack([E[q][0] * np.exp(-(t - E[q][1]) / taus) for q in cands])  # n x taus
            act = np.stack([actr_sum(hist[q], t, d_arr) for q in cands])           # n x d
            res = [rank_stats(-dt, idx), rank_stats(cnt, idx)]
            lndt = np.log(dt)
            for c in ARR_C:
                for j in range(len(taus)):
                    res.append(rank_stats(c * Et[:, j] - lndt, idx))
            for j in range(len(taus)):
                res.append(rank_stats(Et[:, j], idx))
            for j in range(len(d_arr)):
                res.append(rank_stats(np.log(act[:, j]), idx))
            rows.append((hash(f) & 0x7FFFFFFF, t, n, f, [r for r in res]))
        for st, p in files:
            f = folder_of(p)
            if st == "D":
                hist.pop(p, None); E.pop(p, None); folders.get(f, set()).discard(p)
            else:
                if p in E:
                    e0, tu = E[p]
                    E[p] = (e0 * np.exp(-(t - tu) / taus) + 1.0, t)
                else:
                    E[p] = (np.ones(len(taus)), t)
                hist.setdefault(p, []).append(t)
                folders.setdefault(f, set()).add(p)
    H = np.array([[r[0] for r in row[4]] for row in rows])
    H5 = np.array([[r[1] for r in row[4]] for row in rows])
    R = np.array([[r[2] for r in row[4]] for row in rows])
    np.savez_compressed(out, names=np.array(names), hit1=H, hit5=H5, rank=R,
                        ncand=np.array([r[2] for r in rows]), time=np.array([r[1] for r in rows]),
                        folder=np.array([r[3] for r in rows]), n_eligible=n_elig, prob=prob,
                        n_commits=len(commits))
    print(out, "eligible", n_elig, "scored", len(rows), "commits", len(commits))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12000)
