# Problem 13, every outcome (pass, fail, tie, dead end)

| Date | What | Outcome |
|---|---|---|
| 16 Dec | RAM, 6 glimpses, cluttered 60x60 MNIST, 5 seeds | 7.23% error; did not reach its paper's 5.88% (still improving at 120 epochs; no random search for its settings) |
| 16 Dec | Whole-picture convolutional network, same training time | 3.18% error: better than RAM on 5 of 5 seeds (+4.05 points for RAM) |
| 16 Dec | Same network on a 30x30 picture (fewer values read than RAM) | 4.06%: still better than RAM on 5 of 5 seeds |
| 16 Dec | Paper's claim that glimpses beat a convolutional network | Not reproduced against a stronger convolutional network at this budget |
| 16 Dec | Planned 10 seeds | Stopped at 5: the result was the same on every seed and the CPU was needed for problem 14 |
| 16 Dec | 100x100 images and real photographs, where glimpses should help most | Not tested |
