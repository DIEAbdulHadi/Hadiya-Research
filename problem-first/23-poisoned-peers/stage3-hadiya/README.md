# Problem 23, lying peers. Stage 3: Hadiya's memory of each peer: no gain

**The idea.** Hadiya remembers who she has trusted before. On top of FLTrust (stage 2 picked plain FLTrust), each client keeps a memory of how much it has agreed with the server, m = l·m + (1 − l)·max(0, cos), starting at 1, and its trust this round is FLTrust's trust times that memory. A peer that lied before has to agree for a while before it is fully trusted again.

**How l was chosen.** On 5,000 held-out training images (seed 100), against the Krum attack and the Trim attack, l in {0.5, 0.9, 0.99}. Raw results: `select3.json`.

| l | Krum attack | Trim attack | Mean |
|---|---|---|---|
| 0.5 | 0.0556 | 0.0436 | 0.0496 |
| 0.9 | 0.0506 | 0.0474 | 0.0490 |
| 0.99 | 0.0512 | 0.0404 | **0.0458** |
| plain FLTrust (stage 2's held-out runs) | 0.0486 | 0.0414 | 0.0450 |

Validation chose l = 0.99, already a near tie with plain FLTrust on held-out data.

**The test (seed 0, the test images).** Raw results: `test.json`; FLTrust's numbers are stage 1's runs on the same seed.

| Attack | FLTrust | Hadiya's memory, l = 0.99 |
|---|---|---|
| No attack | **0.0185** | 0.0361 |
| Krum attack | **0.0307** | 0.0396 |
| Trim attack | 0.0296 | **0.0245** |
| Scaling backdoor (error / attack success) | 0.0187 / 0.0021 | 0.0188 / 0.0017 |
| Mean error | **0.0244** | 0.0298 |

**Verdict: no gain.** Her memory helps against the Trim attack and changes nothing against the backdoor, but it costs accuracy with no attack and under the Krum attack, and on average it is worse. My reading: with non-IID data, honest clients whose data differs from the server's root set agree less, so the memory keeps their trust low for a long time, and the model learns less from them. One seed only, so this is a first look, not a measured gap.

**Command.** `EMA_CHOSEN=0 MEM_CHOSEN=0.99 SEEDS=1 python3 ../stage1-state-of-the-art/fed.py test` (the selection first: `EMA_CHOSEN=0 python3 ../stage1-state-of-the-art/fed.py select3`).
