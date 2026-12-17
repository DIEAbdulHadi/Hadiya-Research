# Problem 7, adversarial examples. Stage 3: Hadiya's family of three, on top of the stage-2 network

**Result: her way loses here.** I put Hadiya's family rule on top of the stage-2 network (PGD adversarial training with a ramped attack budget): three members that see the same digit differently, and she answers only when all three agree. Against the stage-2 network refusing just as often, and under attacks that know everything about both, the family is fooled into a wrong answer on **13.10%** of attacked images against **6.50%** for the single network: +6.60 points (95% CI +5.67 to +7.53, p = 3.8e-05), worse on all 5 seeds. It also refuses more (+15.74 points (95% CI +13.43 to +18.05, p = 4.6e-05)) and answers correctly far less often (54.12% against 76.46%). I keep this result as it is.

## Her rule, in plain words

When Hadiya is unsure she does not decide alone; she checks with her family. Her earlier test of this rule on its own is in `benchmarks/b11_adversarial/` (small fully connected networks at eps 0.1 and 0.2): there the family was ahead at eps 0.1 and level at eps 0.2. Here it is put on top of the best method from stage 2, at the standard eps of 0.3, with convolutional networks and PGD-100.

- **raw:** the stage-2 network itself, same seed. Its clean accuracy equals stage 2's on every seed, so it is the same network (98.46% clean).
- **coarse:** the same network type, trained the same way, looking at a 2x2-averaged copy of the digit (96.87% clean).
- **smooth:** the same, looking at a 3x3-blurred copy (97.15% clean).

She answers only when all three name the same digit; otherwise she says "I don't know".

**Is it new?** No. Agreement between views as a sign of attack is close to feature squeezing (Xu et al. 2018), and ensembles of robust networks are well studied (Tramer et al. 2018). The test here is whether her version adds anything on top of a strong defence.

## A fair rival and fair attacks

Refusing is itself a defence, so the rival is the stage-2 network refusing when its top probability is below a threshold, set on the held-out images so that it answers as many clean images as the family does.

Both are attacked on the first 1,000 test images at eps = 0.3 with PGD-100 (step 0.01), knowing everything:

- **family:** 2 untargeted starts on the summed outputs; a targeted attack toward each of the 3 likeliest wrong digits; and for the same digits an attack on the weakest member's margin, the attack built to beat an all-agree rule (Tramer et al. 2020).
- **rival:** 2 untargeted starts and the same 3 targeted attacks, which also push its confidence over the threshold.

For each image the worst outcome over all attacks counts. A wrong answer is harm; a refusal is not.

## Results (5 seeds; % of images)

| | Clean: answered | Clean: right | Attacked: wrong (harm) | Attacked: refused | Attacked: right |
|---|---|---|---|---|---|
| Hadiya's family | 96.90 (0.24) | 95.89 (0.24) | 13.10 (0.62) | 32.78 (1.19) | 54.12 (1.43) |
| Stage-2 network, refusing as often | 96.76 (0.30) | 96.30 (0.29) | 6.50 (0.59) | 17.04 (1.53) | 76.46 (1.99) |

Clean columns on all 10,000 test images; attacked columns on the first 1,000. The stage-2 network answering everything is right on 87.00% of attacked images under its 2 untargeted attacks.

Family minus rival, paired by seed: harm +6.60 points (95% CI +5.67 to +7.53, p = 3.8e-05); right under attack -22.34 points (95% CI -25.20 to -19.48, p = 2.7e-05); refused under attack +15.74 points (95% CI +13.43 to +18.05, p = 4.6e-05); right on clean images -0.40 points (95% CI -0.77 to -0.03, p = 0.039). Every number: [`results.md`](results.md), [`attack3.json`](attack3.json).

## Why it loses

- The coarse and smooth members are weaker than the raw one, so the family is only as strong as its weakest view, and an attacker who knows all three can steer them to agree on the same wrong digit.
- Their disagreements on clean images use up the refusals that the single network spends on its truly unsure images.
- At eps 0.1 with small networks her rule helped; at eps 0.3 against an attack aimed at the rule itself it does not. This is the warning of Carlini and Wagner (2017) and Tramer et al. (2020): agreement rules give way to adaptive attacks.

One caveat cuts the other way: the family faced one more kind of attack than the rival (the attack on its own rule), and the results do not record which attack did the harm.

## Limits

- MNIST, a small CNN, 3 epochs of training, CPU only. PGD up to 100 steps, not AutoAttack.
- One family (three views), one agreement rule. Stronger members, a vote instead of full agreement, or members trained together were not tried.

## Run it

```
python3 h3.py train    # trains the 15 networks (about an hour on 4 CPU cores); saves nets/
python3 attack3.py     # attacks, 5 seeds (about 70 minutes per seed on one core; THREADS=4 WORKERS=1 for one seed on all cores)
python3 report3.py     # writes results.md and summary3.json
```

The trained networks (nets/, 69 MB) are not kept in the repository; `h3.py train` makes them again from the same seeds.
