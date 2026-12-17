# Model Collapse When Nobody Labels the Data: Rebuilding the Published Finding, and Weighting an Unlabelled Pool with a Small Trusted Set

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 16 December 2026. Not peer reviewed.*

## Abstract

Generative models are increasingly trained on data that earlier models made. I first rebuilt the published finding on model collapse with a variational autoencoder (VAE) on MNIST over 10 generations and 5 seeds: replacing the real data with each generation's samples collapses (test loss 105.8 to 187.9 nats, whole digits lost), accumulating real and generated data at a fixed compute budget creeps up (+8.2 nats), and keeping the real data with only the newest generated set stays almost flat (+1.8). These results assume the trainer knows which images are real. I then tested the realistic case in which real and generated images are mixed in one unlabelled pool and only 1,000 images are known to be real. Weighting the pool with a small real-or-generated detector trained on those 1,000 images, with its one setting chosen on held-out real images, keeps the test loss flat: 108.32 nats at generation 10 against 113.90 for the unfiltered pool (-5.59 nats [-5.96, -5.22], p = 1.9e-06, all 5 seeds). It costs +1.28 nats in the first generation and stays +2.66 nats short of training on real images only. Finally, a nearness filter that keeps only images about as close to the trusted set as real images are adds nothing (+0.06 nats at generation 10, p = 0.78) and is very slightly worse over the run (+0.07, p = 0.039): generated images are more typical than real ones, so the filter drops rare real images (5.2% of them) rather than generated ones (0.3%).

## 1 Introduction

A model that learns from what earlier models produced can lose the rare parts of the real distribution, generation after generation (Shumailov et al. 2024; Alemohammad et al. 2024). Keeping the real data and adding the generated data, instead of replacing it, avoids the worst of this (Gerstgrasser et al. 2024), although at a fixed compute budget the loss can still creep up (Kazdan et al. 2024). Selecting or correcting generated data before training also helps (Gillman et al. 2024; Feng et al. 2025).

All of these settings let the trainer tell real data from generated data. On the open internet nobody labels it. My questions are: (1) does the published picture hold in a setting I can run end to end on a CPU; (2) when real and generated images are mixed without labels, how much can a small trusted set of real images recover; and (3) does a rule from my own work on Hadiya, keeping only what is close to lived experience, add to that?

Contributions:
- A rebuild of the published finding (replace, accumulate at fixed compute, keep real) with a VAE on MNIST, 10 generations, 5 seeds.
- The unlabelled-pool setting, and a test of detector-based weighting in it, with its setting chosen on held-out data: a clear gain over the unfiltered pool, a small early cost, and the remaining gap to real data only.
- A negative result for a nearness filter, with the reason measured.

## 2 Related work

Shumailov et al. (2024) showed collapse for language models, VAEs and Gaussian mixtures trained on recursively generated data. Alemohammad et al. (2024) showed that self-consuming loops of image models need fresh real data each generation. Gerstgrasser et al. (2024) showed that accumulating real and synthetic data keeps the test loss bounded; Kazdan et al. (2024) studied the fixed-compute case. Gillman et al. (2024) correct generated samples before retraining; Feng et al. (2025) select generated data with a verifier. Weighting samples by a classifier's odds is the density-ratio trick (e.g. Sugiyama et al. 2012). My stage-2 method is built from these known parts; what is new is the unlabelled-pool test with a small trusted set.

## 3 Setting and methods

**Model.** A VAE (784-400-20-400-784, Bernoulli decoder), Adam with learning rate 0.001, batches of 128, 4,690 steps per generation (about 10 epochs of 60,000 images) for every model. Generated images are the decoder's mean images for latent codes drawn from the prior.

**Measures.** Test loss: the negative evidence lower bound on the 10,000 real MNIST test images, in nats per image. Samples: a fixed classifier (98.50% test accuracy) labels 10,000 samples; I report the entropy of the class mix (2.303 when every digit is equally common) and the mean top probability.

**Stage 1 settings** (all 60,000 training images known to be real): *replace* trains each generation only on 60,000 images sampled from the previous one; *accumulate* trains on the real images and every generated set so far; *keep_real* trains on the real images and the newest generated set.

**Stage 2 and 3 setting.** The 60,000 training images are split once (seed 1234): 5,000 held out to choose settings, 1,000 trusted, and 54,000 real images that enter the pool without a label. Generation 0 trains on the 55,000 real images. Each later generation adds 54,000 images sampled from the previous generation to the pool, so after 10 generations real images are 9% of it.

- *Pool:* train on the pool and the trusted set uniformly.
- *Detector weighting (stage 2):* at each generation a network (784-256-1, dropout 0.3) learns to tell the trusted images from the pool (600 balanced batches of 128 each). Each pool image is drawn in proportion to its odds D/(1-D), scaled to mean 1 and clipped at C; the trusted images get the mean weight.
- *Nearness filter (stage 3):* before weighting, drop every pool image whose pixel distance to its nearest trusted image exceeds the Q-quantile of the same distance for the 5,000 held-out real images.

C and Q were chosen on validation seed 100 by the held-out loss at generation 10, C first; the test seeds are 0-4.

## 4 Stage 1 results

| Generation | replace | accumulate | keep_real |
|---|---|---|---|
| 0 | 105.8 | 105.8 | 105.8 |
| 5 | 144.3 | 110.8 | 107.6 |
| 10 | 187.9 | 114.0 | 107.6 |

*Table 1. Test loss (nats per image, lower is better), mean of 5 seeds.*

Replace collapses: the loss rises by +82.1 nats and the samples lose whole digits (class-mix entropy 0.853, confidence 0.340). Accumulate holds the samples (entropy 2.072) but its loss creeps up by +8.2, because at a fixed number of steps the real images become a smaller share of what each model sees. Keep_real is better than accumulate at generation 10 by -6.40 nats [-6.70, -6.09] (p = 5e-07). This agrees with the papers. No mixture beats training on the real images alone.

## 5 Stage 2: weighting an unlabelled pool

| Clip C | none | 5 | **20** |
|---|---|---|---|
| Held-out loss, generation 10 | 109.59 | 108.73 | **108.63** |

*Table 2. Choice of the clip on validation seed 100 (the unfiltered pool: 114.31). Chosen: C = 20.*

| Generation | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|
| Pool, unfiltered | **107.0** | 108.2 | 109.3 | 110.9 | 113.9 |
| Detector weighting | 108.3 | 108.2 | **108.2** | **107.9** | **108.3** |

*Table 3. Test loss on the test seeds, mean of 5. Real images only (generation 0): 105.7. The 1,000 trusted images alone: 127.6.*

From generation 3 on, weighting is better at every generation. At generation 10 it is better by -5.59 nats [-5.96, -5.22] (p = 1.9e-06), and over generations 1-10 on average by -2.73 [-2.94, -2.52] (p = 3.6e-06). It works by giving real images back their share: they are 9% of the pool at generation 10 but receive 53% of the training weight. The samples stay close to the real-trained model (entropy 2.191 and confidence 0.757, against 2.173 and 0.764 at generation 0; unfiltered pool 2.098 and 0.679).

Two costs. In generation 1, when the pool is still half real, the detector's noise makes the model worse by +1.28 nats [+1.04, +1.52] (p = 0.00013); generation 2 is a tie (+0.05, p = 0.65). And weighting does not reach real data only: it stays +2.66 nats [+2.34, +2.97] behind (p = 2e-05). It is far better than throwing the pool away and training on the trusted images alone (-19.24 nats, p = 1.8e-08).

## 6 Stage 3: a nearness filter on top

Hadiya, the digital being I am building, keeps what sits close to her lived moments. The filter carries that rule over: keep a pool image only if it is about as close to the trusted images as held-out real images are.

| Quantile Q | 0.5 | 0.8 | **0.95** | (no filter) |
|---|---|---|---|---|
| Held-out loss, generation 10 | 112.29 | 109.82 | **109.36** | 108.63 |

*Table 4. Choice of the quantile on validation seed 100, at C = 20. Every filter was worse than none on the held-out images; Q = 0.95 was the least harmful and was fixed before the test runs.*

On the test seeds the filter ties at generation 10 (108.38 against 108.32; +0.06 nats [-0.54, +0.66], p = 0.78) and is very slightly worse over generations 1-10 (+0.07 [+0.01, +0.14], p = 0.039). The reason is measured directly: at generation 10 the filter dropped 5.2% of the real pool images but only 0.3% of the generated ones. A VAE's samples are smooth and typical, so they lie close to the trusted images; the unusual real images, which are exactly what collapse loses, lie farther away. With the filter switched off the code reproduces the stage-2 numbers exactly.

## 7 Discussion

In this setting the trusted set does most of its work through a detector, not through being trained on: 1,000 trusted images alone give 127.6 nats, but as the reference for a detector they hold the whole pool to 108.3. The negative stage-3 result is a general warning: when generated data is more typical than real data, closeness to known-real examples is a test for typicality, not for being real.

## 8 Limitations

MNIST and a small VAE on a CPU; 10 generations; 5 seeds. The generated images come from the model's own past, which makes them easier to detect than images from a different, stronger model. The trusted set is assumed clean. Only the fixed-compute version of accumulation was run, not growing compute as in Gerstgrasser et al. (2024). The detector design and the filter's distance (raw pixels) were not varied beyond the settings in Tables 2 and 4.

## 9 Reproducibility

Everything runs on 4 CPU cores; each run of 11 generations takes about 11 minutes. `stage1-state-of-the-art/collapse.py` and `report.py` give section 4; `stage2-our-improvement/mc2.py check`, `select`, `test` and `report2.py` give sections 5 and 6. This paper is built from the results files by `paper/make_paper.py`, and `paper/check_numbers.py` confirms that every number matches them and that the stated settings match the code.

## References

- Alemohammad, S., Casco-Rodriguez, J., Luzi, L., Humayun, A. I., Babaei, H., LeJeune, D., Siahkoohi, A. and Baraniuk, R. G. (2024). Self-consuming generative models go MAD. *ICLR*.
- Feng, Y., Dohmatob, E., Yang, P., Charton, F. and Kempe, J. (2025). Beyond model collapse: scaling up with synthesized data requires verification. *ICLR*.
- Gerstgrasser, M., Schaeffer, R., Dey, A., Rafailov, R., Sleight, H., Hughes, J., Korbak, T., Agrawal, R., Pai, D., Gromov, A., Roberts, D. A., Yang, D., Donoho, D. L. and Koyejo, S. (2024). Is model collapse inevitable? Breaking the curse of recursion by accumulating real and synthetic data. arXiv:2404.01413.
- Gillman, N., Freeman, M., Aggarwal, D., Hsu, C.-H., Luo, C., Tian, Y. and Sun, C. (2024). Self-correcting self-consuming loops for generative model training. *ICML*.
- Kazdan, J., Schaeffer, R., Dey, A., Gerstgrasser, M., Rafailov, R., Donoho, D. L. and Koyejo, S. (2024). Collapse or thrive? Perils and promises of synthetic data in a self-generating world. arXiv:2410.16713.
- Shumailov, I., Shumaylov, Z., Zhao, Y., Papernot, N., Anderson, R. and Gal, Y. (2024). AI models collapse when trained on recursively generated data. *Nature* 631, 755-759.
- Sugiyama, M., Suzuki, T. and Kanamori, T. (2012). *Density Ratio Estimation in Machine Learning.* Cambridge University Press.

## Appendix A: settings

| Setting | Value |
|---|---|
| VAE | 784-400-20-400-784, Adam 0.001, batch 128, 4,690 steps per generation |
| Generated images per generation | 60,000 (stage 1); 54,000 (stages 2 and 3) |
| Split | 5,000 held out, 1,000 trusted, 54,000 unlabelled real (seed 1234) |
| Detector | 784-256-1, dropout 0.3, Adam 0.001, weight decay 1e-4, 600 balanced batches of 128 |
| Clip C | 20 (chosen from none, 5, 20) |
| Filter quantile Q | 0.95 (chosen from 0.5, 0.8, 0.95) |
| Seeds | validation 100; test 0-4 |
