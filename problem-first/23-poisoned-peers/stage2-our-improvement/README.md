# Problem 23, stage 2: a steadier server reference (my improvement): no gain

**The idea.** FLTrust trusts each client by how much its update points the same way as the server's own update, made from 100 clean examples. That server update is noisy from round to round. My change keeps a running average of the server's own updates, r = b·r + (1 − b)·g, and measures every client against r instead. With b = 0 it is exactly FLTrust (checked: 0.9057 = 0.9057 in a 15-round run).

**How b was chosen.** On 5,000 held-out training images (seed 100, never the test images), against the two attacks built to beat robust combiners (the Krum attack and the Trim attack), b in {0, 0.5, 0.9, 0.99}, 2,000 rounds each, the same setting as stage 1. Raw results: `select2.json`. Command: `python3 ../stage1-state-of-the-art/fed.py select2`.

| b | Held-out error, Krum attack | Held-out error, Trim attack | Mean |
|---|---|---|---|
| 0 (FLTrust) | 0.0486 | 0.0414 | **0.0450** |
| 0.5 | 0.0860 | 0.0604 | 0.0732 |
| 0.9 | 0.1490 | 0.1062 | 0.1276 |
| 0.99 | 0.1374 | 0.1356 | 0.1365 |

**Verdict: no gain.** Every amount of smoothing makes the model worse under both attacks, and the more smoothing the worse. Validation picks b = 0, which is FLTrust itself, so stage 2 adds nothing and is not run on the test images. My reading: an averaged reference lags behind the model as it learns, so honest updates from later rounds point away from it and lose trust, while the attackers lose little. One seed of held-out runs.

**Left open.** A variant that smooths only the reference's length and keeps this round's direction would avoid the lag; it is not run.
