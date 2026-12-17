# Stage 3: Hadiya's family against one network refusing as often

Produced by `python3 report3.py`. Mean (SD) over 5 seeds, %.

| | Clean: answered | Clean: right | Attacked: wrong (harm) | Attacked: refused | Attacked: right |
|---|---|---|---|---|---|
| Hadiya's family (answers only when all three agree) | 96.90 (0.24) | 95.89 (0.24) | 13.10 (0.62) | 32.78 (1.19) | 54.12 (1.43) |
| Stage-2 network, refusing below a threshold (equal clean coverage) | 96.76 (0.30) | 96.30 (0.29) | 6.50 (0.59) | 17.04 (1.53) | 76.46 (1.99) |

Stage-2 network answering everything (no refusal), right under the same untargeted attacks: 87.00 (1.31).

## Family minus rival, paired by seed

- **harm:** +6.60 points [+5.67, +7.53], p = 3.8e-05
- **right under attack:** -22.34 points [-25.20, -19.48], p = 2.7e-05
- **refused under attack:** +15.74 points [+13.43, +18.05], p = 4.6e-05
- **right on clean images:** -0.40 points [-0.77, -0.03], p = 0.039