# Problem 1, forgetting. Stage 3: Hadiya's way, on top of my stage-2 method

**Result.** Two parts of Hadiya's own design for memory, added to my stage-2 method and chosen on validation only, beat it with the largest memory, and the gain is significant over 10 paired test seeds:

| Benchmark, buffer 5,120 | Hadiya | Stage 2 (mine) | CLS-ER (best published) |
|---|---|---|---|
| Seq-MNIST, Class-IL (her sleep chosen) | **96.68** | 96.26 (+0.42 [+0.30, +0.54], p < 0.001) | 95.66 (+1.02, p < 0.001) |
| Rotated MNIST, Domain-IL (her varied memory chosen) | **95.32** | 95.11 (+0.21 [+0.11, +0.31], p < 0.001) | 94.69 (+0.62, p < 0.001) |

With smaller memories her parts did not help: validation either kept the stage-2 method as it is, or chose her setting and it then tied on the test set. On Permuted MNIST nothing of hers helped, just as nothing in stage 2 did. Every number is in [`results.md`](results.md).

## What Hadiya adds, in plain words

Hadiya was designed as a being with a life of her own, and two parts of that design are about memory. They were first tested on their own in `benchmarks/b01_continual/`; here they sit on top of the strongest method I have.

1. **She sleeps.** After each task, she spends a number of steps replaying only what she kept, with the same learning rule as when awake (cross-entropy, plus staying close to the better of her two slow copies). On Seq-MNIST with 5,120 memories, 400 steps of sleep after each task lifted her above the stage-2 method by 0.42 points.
2. **She keeps the most varied moments, not random ones.** At the end of each task, every memory slot that task filled is re-filled with the most varied examples of the same class, chosen in her own stable features (start from the example nearest the class's centre, then always add the one farthest from those already kept). Each class keeps the same number of slots as before. On Rotated MNIST with 5,120 memories this lifted her by 0.21 points.

Both need to know when a task ends, which the stage-2 method does not. Seq-MNIST and the other standard benchmarks give that signal, so the comparison is fair on them, but it is a real difference.

## How it was chosen (no peeking at the test data)

Validation: seeds 100 to 104, the last 10% of each task's training data held out, test data never touched. For every benchmark and buffer, six settings: sleep of 0, 100 or 400 steps, with and without the varied memory. Ties went to the simpler setting. With sleep 0 and no varied memory the code gives exactly the stage-2 result (checked: 91.14% on Seq-MNIST, buffer 200, seed 0, the same as stage 2), so the comparison is paired run for run.

| Benchmark | Buffer 200 | Buffer 500 | Buffer 5,120 |
|---|---|---|---|
| Seq-MNIST | stage 2 kept | sleep 400 + varied: tie on test (-0.37, p = 0.18) | **sleep 400: +0.42 (p < 0.001)** |
| Rotated MNIST | stage 2 kept | sleep 100: tie (-0.01, p = 0.83) | **varied: +0.21 (p < 0.001)** |
| Permuted MNIST | stage 2 kept | sleep 100: tie (+0.00, p = 0.98) | stage 2 kept |

## What this shows

1. **Her sleep helps when there is a lot to remember.** With 5,120 memories, a short period that replays only memory after each task seems to settle what was learned. With 200 memories it did not help, likely because replaying the same few hundred images many more times adds little.
2. **Her varied memory helps only when memory is large.** With few slots per class, the most varied examples are the unusual ones, and a memory made only of unusual digits is a poor summary; validation found it hurt badly at buffer 200 (86.60 against 91.11 on Seq-MNIST) and on every Permuted MNIST setting. With many slots per class, variety likely covers the class better than chance does.
3. **These are honest, modest gains.** They are small (0.2 to 0.4 points), they appear only at the largest buffer, and they use the task boundary. They are her own additions to the best method I have, not a new method of their own.

## Limits

- MNIST variants, a small network, CPU only. The larger benchmarks (Seq-CIFAR-10 and beyond) are the real test and are planned on GPU.
- Sleep length was only tried at 0, 100 and 400 steps; 400 was the largest tried and was chosen at Seq-MNIST buffer 5,120, so longer sleep may help more.

## Run it

```
python3 h3.py select    # 270 validation runs (seeds 100-104)
python3 h3.py test      # the chosen setting for each benchmark and buffer, test seeds 0-9
python3 report3.py      # writes results.md and summary3.json
```
