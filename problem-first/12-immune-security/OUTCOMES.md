# Problem 12, every outcome (pass, fail, tie, dead end)

| Date | What | Outcome |
|---|---|---|
| 11 Dec | My simulated immune system (`research/009`): danger + fever + memory against single defences | Layers won when refusing is cheap; memory alone won when refusing costs more |
| 16 Dec | NSL-KDD, negative selection, first version (detectors only near self) | **Fail:** 7.03% caught, AUROC 0.16 (worse than chance ranking): attacks far from self were not covered by any detector |
| 16 Dec | NSL-KDD, negative selection fixed (half the detectors anywhere in the space) | Still the weakest kind of innate detector: 56.32% against 82.23% for the distance to the nearest normal record |
| 16 Dec | NSL-KDD, learned memory alone | Best or tied: 83.47%, and 78.97% of attack kinds never seen in training |
| 16 Dec | NSL-KDD, memory + innate layer chosen on validation | Unstable: +1.06 points in run 1, -1.45 in run 2; helps known kinds, hurts new kinds |
| 16 Dec | UNSW-NB15, memory + nearest-record layer fixed in advance (the hypothesis) | **Fail:** -0.58 points, false alarms 3.35% against 1.02% |
| 16 Dec | UNSW-NB15, negative selection against nearest record | Fail: -22.07 points |
| 16 Dec | Fever (caution after each caught attack) on real traffic | Not tested: no time order in these copies; needs a timed trace |
| 16 Dec | UNSW-NB15 attack kinds | Not available in the copy I could reach (only attack or normal) |
