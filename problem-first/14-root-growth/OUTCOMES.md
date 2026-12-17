# Problem 14, every outcome (pass, fail, tie, dead end)

| Date | What | Outcome |
|---|---|---|
| 16 Dec | First runs: every sparse network stuck at 10% (chance) | Bug, found and fixed before any result: the same seed drew the connection pattern and the weights, so every kept weight was negative |
| 16 Dec | First runs before that fix also learned very slowly | Fixed: sparse weights are scaled so each neuron's input keeps the full network's spread |
| 16 Dec | Roots against RigL and SET, 10 seeds | Tie: -0.04 and -0.02 points |
| 16 Dec | Any rewiring rule against a fixed sparse network | Fail: all three slightly behind (-0.13 to -0.16 points, not significant) |
| 16 Dec | Sparse (4.8% of weights) against dense | Dense ahead by 2.74 points on 10 of 10 seeds |
| 16 Dec | Roots' cost | Slower than RigL in my code (8.1 against 5.9 minutes) |
| 16 Dec | Longer training, CIFAR, routing | Not tested |
