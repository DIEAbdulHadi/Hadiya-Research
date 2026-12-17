# Proof A on real data: which file of a folder is needed next, in seven large open-source histories

16 December 2026. Every number below is in `results.txt` or `changed_need_cut.txt`, written by the code in this folder.

## Result in one paragraph

On 79,726 real moments of need from the public histories of Django, Flask, Go, NumPy, Rails, React and scikit-learn, my Arrhenius rule **does not beat ACT-R**. With each rule tuned on half of the folders and tested on the other half, ACT-R finds the needed file first 34.38% of the time and my rule 33.11%: ACT-R is ahead on all 10 splits (difference -1.27 points, from -1.08 to -1.59, p < 0.001 on every split), on the split by time (-1.50 points, 95% CI -1.87 to -1.14) and on all seven projects (significant on five). With the published settings of both rules (mine: 1,500 J/mol per use, 90 days; ACT-R: decay 0.5) the two **tie** (-0.38 points, significant on 4 of 10 splits; on the time split -0.04, p = 0.89). My rule clearly beats newest-first (+2.73 points) and a plain fading count of uses (+1.37 points), on all 10 splits. **Verdict: a loss to the field's standard model once both are tuned; a tie at published settings.**

## The test (set before running)

- **Why this data.** My paper's own falsification test names "a codebase's file opens". A commit history is a public, timestamped record of exactly that: which file was used, when, among files that share a cue.
- **Cue and memories.** The cue is a folder. The memories are the files in it that have been changed at least once before.
- **A use** is a commit (merges left out) that changes the file. A file that is deleted leaves the folder. Commits touching more than 50 files (sweeps, renames, formatting) are left out entirely.
- **The task.** At each commit, for each changed file that had been used before, in a folder holding at least two used files, every rule ranks the used files of that folder from the history before that commit only. Hit at 1 if the needed file is ranked first; hit at 5 if it is in the top five; ties are shared out evenly. No scoring in a project's first 180 days.
- **Sampling.** All eligible events of Flask (7,075) and a random sample of about 12,000 from each other project (Django 85,655 eligible, Go 194,757, NumPy 68,720, Rails 163,033, React 62,320, scikit-learn 67,479).
- **Rules.**
  - My Arrhenius rule, computed exactly in log form: score = c × (fading count of uses, time constant TAU) - ln(days since last use), c = EA_USE / RT (`../proof/PROOF.md`, result 1). Published: c = 0.582, TAU = 90 days. Tuned over c in {0.05, 0.1, 0.2, 0.3, 0.582, 1, 2, 4} and TAU in {7, 30, 90, 180, 365} days.
  - ACT-R base-level activation, ln Σ (t - t_j)^-d over all past uses, summed exactly (no approximation). Published d = 0.5; tuned over d from 0.1 to 1.0.
  - Newest first; most used over the whole history; a fading count of uses alone (the frequency half of my rule without the recency term), TAU tuned.
- **Splits.** 10 random halves of the 3,463 folders that have scored events (tune on one half, test on the other), one split by time (tune on each project's earlier half of events, test on the later half), and each project held out in turn with settings tuned on the other six.
- **Statistics.** Folders are the independent units: a sign-flip test on folder sums of paired differences (10,000 flips) and a bootstrap over folders for 95% intervals.

## Results

Chance (one random file) would find the needed file first 10.03% of the time; a folder offers 42.5 used files on average.

| Rule (10 folder splits, test halves) | Recall@1 | Recall@5 | Mean rank | Settings chosen |
|---|---|---|---|---|
| ACT-R, tuned | **34.38%** | **70.34%** | **8.19** | d = 0.7 or 0.8 |
| ACT-R, published (d = 0.5) | 33.31% | 69.41% | 8.47 | |
| My rule, tuned | 33.11% | 69.34% | 8.53 | c 0.1-0.2, TAU 90-180 days |
| My rule, published (1,500 J/mol, 90 days) | 32.93% | 69.28% | 8.53 | |
| Fading count of uses alone, tuned | 31.73% | 68.04% | 8.81 | TAU 7 days |
| Newest first | 30.38% | 67.02% | 9.03 | |
| Most used | 26.30% | 62.01% | 11.59 | |

| Paired comparison | Recall@1 difference | Splits ahead / behind | p (each split) |
|---|---|---|---|
| Mine tuned - ACT-R tuned | **-1.27 points** (-1.08 to -1.59) | 0 / 10 | < 0.001 on all 10 |
| Mine published - ACT-R published | -0.38 points (-0.71 to +0.01) | 1 / 9 | < 0.05 on 4 of 10 |
| Mine tuned - newest first | +2.73 points | 10 / 0 | < 0.001 on all 10 |
| Mine tuned - fading count alone | +1.37 points | 10 / 0 | < 0.001 on all 10 |

By time (tune on the past, test on the future): ACT-R tuned 31.96%, mine tuned 30.46%, mine published 30.63%, ACT-R published 30.66%. Mine tuned minus ACT-R tuned -1.50 points (95% CI -1.87 to -1.14, p < 0.001); published against published -0.04 (95% CI -0.55 to +0.48, p = 0.89).

Each project held out (tuned on the other six), mine tuned minus ACT-R tuned: Django -1.91 (p < 0.001), scikit-learn -1.98 (p < 0.001), Rails -1.76 (p < 0.001), NumPy -1.15 (p = 0.001), Go -0.75 (p = 0.008), Flask -0.23 (p = 0.25), React -0.12 (p = 0.54). Behind in all seven.

## Where each rule does well (exploratory, chosen after seeing the result)

This split looks at the answer, so it describes, it does not test (`changed_need_cut.py`).

| | Stable need (needed file = lifetime most-used), 22,052 events | Need had moved, 57,674 events |
|---|---|---|
| My rule, published | 71.87% | 17.53% |
| ACT-R d = 0.5 | **84.42%** | 13.18% |
| ACT-R d = 0.8 | 75.72% | 18.05% |
| Newest first | 54.21% | **20.76%** |

When the need had moved, my rule does beat ACT-R at its published decay (17.53% against 13.18%), which is the effect my simulation found. But tuned ACT-R gets the same benefit by decaying faster, and on these histories the cost of my rule on stable needs is larger than its gain on moved ones.

## What this shows, and what it does not

- **Shown:** on real records of use, my rule is a good recency-frequency rule (well above newest-first, most-used and a fading count alone) and equal to ACT-R as both were published, but a tuned ACT-R is better, everywhere I looked.
- **Why, in plain words:** ACT-R's power law keeps a long tail of old uses at a small weight; my rule forgets old uses completely after a few TAU. In code, files that were central long ago often come back, and the long tail pays.
- **Not shown:** anything about human memory or about Hadiya's memory. This is one kind of record (code changes), and a commit is not a recall. Folders are a rough cue.
- **The simulation result stands for its own world.** My 9 December simulation (54.3% against 50.9%) used ACT-R at d = 0.5, untuned, in a world built so that every memory's need changes once. Here, with real data and both rules tuned, that lead does not carry over.

## Run it

`sh get_data.sh` (clones the seven histories without file contents and writes the logs), then the commands at the end of that script. Exact ACT-R sums take about 10 minutes on 4 CPU cores. I checked that the faster approximation in the code (newest 100 uses exact, older ones by Petrov's 2006 formula) changes the rank on only 0.03% to 0.17% of Django events; the results here use the exact sums.
