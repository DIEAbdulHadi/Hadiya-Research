# Problem 9, model collapse. Stage 3: Hadiya's nearness filter

**Result: no gain.** Hadiya keeps only what sits as close to her lived moments as real experience does. Here: before weighting, drop every pool image that is farther from its nearest trusted image than 95% of held-out real images are. On top of stage 2 it ties at generation 10 (108.38 against 108.32, p = 0.78) and is very slightly worse over generations 1-10 (+0.07 nats, p = 0.039, all 5 seeds).

## Why it fails here

The filter dropped about 5% of the real images in the pool but only about 0.3% of the generated ones. Generated images from a VAE are smooth and typical, so they sit close to the trusted images; real images include the unusual ones, which are exactly what the generator forgets. A nearness rule therefore keeps the generated images and throws away the rare real ones, the opposite of what collapse needs. A tighter filter was worse on the held-out images (quantile 0.5: 112.29; 0.8: 109.82; 0.95: 109.36; stage 2 alone: 108.63).

This is a clear lesson for her design: "close to what I have lived" is the wrong test for "real" when fakes are more typical than reality.

## Fairness

Same seeds, same splits, same detector setting (clip 20) as stage 2; only the filter is added, with its quantile chosen on the held-out real images before the test runs. With the filter switched off, the code gives exactly the stage-2 numbers (`python3 ../stage2-our-improvement/mc2.py check`).

## Results

The tables are in [`results.md`](results.md) (the same file as stage 2's, built by `../stage2-our-improvement/report2.py`).
