# Problem 2, stability and plasticity. Stage 2: my improvement on the best

**Result: a small, significant gain from combining two known fixes.** L2 Init with ReDo's recycling of silent units scored 88.61% online accuracy over all 500 tasks against 88.45% for L2 Init alone, the stage-1 winner: +0.15 points (95% CI +0.10 to +0.21, paired t p = 0.0015, 5 test seeds, all five in its favour). Over the last 50 tasks it is +0.12 (p = 0.023). Neither loses any ability to learn over 500 tasks.

**Is it new? No.** Both parts are published (Kumar et al. 2023; Sokar et al. 2023). Using them together is a natural step; I found no paper that reports this exact pair on this benchmark, but I do not claim it as an invention. The gain is small: this benchmark is close to solved by L2 Init alone.

**My own idea did not work.** I tried a new rule: pull each hidden unit toward its starting weights with a strength that falls with how useful the unit is (usefulness measured as continual backprop measures it), so that units the network relies on keep what they learned and idle units are renewed. On the selection seeds it scored 87.77%, below plain L2 Init (88.13%). It is kept in the code (`ul2init` in `../stage1-state-of-the-art/plast.py`) and in `select.json`.

## How it was chosen

Candidates were scored on the same 3 selection seeds and the first 200 tasks as in stage 1; the best went to the 5 test seeds over 500 tasks.

| Candidate | Selection score (200 tasks, 3 seeds) |
|---|---|
| L2 Init + ReDo | **88.23** (chosen) |
| L2 Init alone (stage 1 winner, for reference) | 88.13 |
| L2 Init + continual backprop | 88.09 |
| Mine: usefulness-weighted L2 Init (strength 0.003) | 87.77 |
| Layer norm + L2 Init (0.001) | 87.74 |
| Mine (0.001) | 87.65 |
| Mine (0.0003) | 86.99 |
| Layer norm + L2 Init (0.0001) | 86.54 |

## Run it

```
python3 select2.py select   # 21 runs
python3 select2.py test     # 5 runs, 500 tasks
```
