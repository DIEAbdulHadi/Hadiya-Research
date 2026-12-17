# Problem 9, model collapse. Stage 2: telling real from generated in an unlabelled pool

**Result: a clear gain.** When real and generated images are mixed in one pool with no labels, weighting the pool with a small real-or-generated detector, trained on 1,000 trusted real images, keeps the test loss flat over 10 generations: 108.3 nats at generation 10 against 113.9 for training on the pool as it is (5.59 nats better, p = 1.9e-06, all 5 seeds). It does not reach real images only (105.7), and it costs a little in the first generation.

## The question

Stage 1 assumed what the papers assume: that the trainer knows which images are real. On the internet nobody labels them. So the realistic case is a pool where real and generated images sit together, and only a small set is known for sure to be real. Accumulating the pool as it is lets the real share fall every generation (from 100% to 9% after 10 generations), and the test loss creeps up as in stage 1.

## What I built

A detector, not a new generator. At each generation a small network (784-256-1) learns to tell the 1,000 trusted real images from the pool. Its odds D/(1-D) say how much more an image looks like the trusted real ones than like the pool as a whole; that is the classic density-ratio trick. Each pool image is then drawn for training in proportion to that weight, scaled to mean 1 and clipped at 20. The trusted images are in the training set too. The generator is the same VAE, with the same number of training steps, as in stage 1. Detector-based weighting and filtering are known ideas (Feng et al. 2025 select generated data with a verifier; the density-ratio trick is older); what is new here is testing them in the unlabelled-pool case against the stage-1 settings.

Split of the 60,000 MNIST training images: 5,000 held out to choose settings, 1,000 trusted, 54,000 real images in the unlabelled pool. Every generation adds 54,000 generated images to the pool.

## Choosing the setting (seed 100, scored on the 5,000 held-out real images)

| Clip | Held-out loss at generation 10 |
|---|---|
| 5 | 108.73 |
| **20** | **108.63** |
| none | 109.59 |
| (pool, no weighting) | 114.31 |

## Results (test seeds 0-4; full table in [`results.md`](results.md))

| Generation | Pool, unfiltered | Detector weighting |
|---|---|---|
| 0 | 105.7 | 105.7 |
| 1 | **107.0** | 108.3 |
| 3 | 109.3 | **108.2** |
| 5 | 110.9 | **107.9** |
| 10 | 113.9 | **108.3** |

- **Flat instead of creeping:** from generation 3 on, weighting is better at every generation; at generation 10 by 5.59 nats [-5.96, -5.22], p = 1.9e-06; over generations 1-10 on average by 2.73 nats (p = 3.6e-06).
- **It works by giving real images back their share:** real images are 9% of the pool at generation 10 but get 53% of the training weight.
- **The cost:** in generation 1 the detector's noise costs 1.28 nats against the pool (p = 0.00013), when the pool is still half real. Generation 2 is a tie.
- **Not as good as knowing:** real images only (generation 0) stays 2.66 nats better (p = 2e-05). Training on the 1,000 trusted images alone is far worse (127.6).
- **Samples:** digit mix 2.191 and classifier confidence 0.757 at generation 10, close to the real-trained model (2.173, 0.764) and better than the unfiltered pool (2.098, 0.679).

## Limits

MNIST, a small VAE, CPU only, 10 generations, one detector design. The generated images here come from the model's own past, so a detector has an easy job; images from a stronger, different model would be harder to tell apart. The trusted set (1,000 images) is assumed clean.

## Run it

```
python3 mc2.py check      # habits-off check: stage 3 with its filter off gives exactly the stage-2 numbers
python3 mc2.py select     # validation seed 100 (about 25 minutes on 4 CPU cores); writes select.json
python3 mc2.py test       # test seeds 0-4 (about 45 minutes); writes runs.json
python3 report2.py        # writes results.md and summary.json here and in ../stage3-hadiya/
```
